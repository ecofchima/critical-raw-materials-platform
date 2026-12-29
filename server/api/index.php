<?php
/* Accounts, comments, likes and newsletter consent for the CRMP site. One file, called by js/account.js as api/?a=ACTION.
   Safety: passwords are stored as Argon2id (or bcrypt) hashes. Session and email links are random, and only their SHA-256 is stored.
   Every change needs the header X-CRMP and the origin of the site, so another site cannot act for a reader. All SQL uses parameters. */
declare(strict_types=1);
ini_set('display_errors', '0');
date_default_timezone_set('UTC');
header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');
header('X-Content-Type-Options: nosniff');
header('Referrer-Policy: no-referrer');

const NOTICE = '2026-12';            // version of the privacy notice a person agrees to
const COOKIE = 'crmp_session';
const SESSION_DAYS = 14;

final class Stop extends Exception {}
$later = [];                          // work done after the answer is sent, such as email

function stop(string $text, int $code = 400): never { throw new Stop($text, $code); }
function answer(array $data, int $code = 200): never {
  global $later;
  http_response_code($code);
  echo json_encode($data, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_INVALID_UTF8_SUBSTITUTE);
  if (function_exists('litespeed_finish_request')) litespeed_finish_request();
  elseif (function_exists('fastcgi_finish_request')) fastcgi_finish_request();
  foreach ($later as $job) { try { $job(); } catch (Throwable $e) { error_log('CRMP: ' . $e->getMessage()); } }
  exit;
}

/* ---------- settings and database ---------- */
function config(): ?array {
  static $c = false;
  if ($c === false) {
    $c = null;
    foreach ([dirname(__DIR__, 2) . '/crmp-private/config.php', __DIR__ . '/config.php'] as $f) if (is_file($f)) { $x = require $f; if (is_array($x)) { $c = $x; break; } }
  }
  return $c;
}
function filled(): array {           // names of the settings that are still empty
  $c = config() ?? [];
  return array_values(array_filter(['site', 'db_name', 'db_user', 'db_password', 'mail_user', 'mail_password', 'owner', 'contact', 'admin_email'], fn($k) => trim((string)($c[$k] ?? '')) === ''));
}
function db(): PDO {
  static $d = null;
  if ($d) return $d;
  $c = config();
  $d = new PDO('mysql:host=' . ($c['db_host'] ?? 'localhost') . ';dbname=' . $c['db_name'] . ';charset=utf8mb4', $c['db_user'], $c['db_password'],
    [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION, PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC, PDO::ATTR_EMULATE_PREPARES => false]);
  $d->exec("SET time_zone = '+00:00'");
  try { $d->query('SELECT 1 FROM settings LIMIT 1'); }
  catch (PDOException $e) {
    if ($e->getCode() !== '42S02') throw $e;      // the tables do not exist yet
    foreach (array_filter(array_map('trim', explode(';', preg_replace('/^--.*$/m', '', file_get_contents(__DIR__ . '/schema.sql'))))) as $q) $d->exec($q);
  }
  return $d;
}
function q(string $sql, array $p = []): PDOStatement { $s = db()->prepare($sql); $s->execute($p); return $s; }
function now(int $plus = 0): string { return gmdate('Y-m-d H:i:s', time() + $plus); }
function secret(): string {           // made once by the server itself, used to hide addresses in the table of attempts
  static $s = null;
  if (!$s) { q("INSERT IGNORE INTO settings (k, v) VALUES ('secret', ?)", [bin2hex(random_bytes(32))]); $s = q("SELECT v FROM settings WHERE k = 'secret'")->fetchColumn(); }
  return $s;
}
/* stops repeated tries. The key is hidden, so the table holds no address of a person */
function limit(string $what, string $who, int $max, int $seconds, string $text = 'Too many tries. Please wait a while and try again.'): void {
  $k = hash_hmac('sha256', $what . '|' . strtolower($who), secret());
  if ((int)q('SELECT COUNT(*) FROM attempts WHERE k = ? AND at > ?', [$k, now(-$seconds)])->fetchColumn() >= $max) stop($text, 429);
  q('INSERT INTO attempts (k, at) VALUES (?, ?)', [$k, now()]);
}
function ip(): string { return $_SERVER['REMOTE_ADDR'] ?? ''; }
function tidy(): void {
  if (random_int(1, 50) !== 1) return;
  q('DELETE FROM attempts WHERE at < ?', [now(-86400)]);
  q('DELETE FROM tokens WHERE expires_at < ?', [now()]);
  q('DELETE FROM sessions WHERE expires_at < ?', [now()]);
  q('DELETE FROM users WHERE confirmed_at IS NULL AND created_at < ?', [now(-7 * 86400)]);
}

/* ---------- email ---------- */
function mailer(): PHPMailer\PHPMailer\PHPMailer {
  foreach (['Exception', 'PHPMailer', 'SMTP'] as $f) require_once __DIR__ . "/PHPMailer/$f.php";
  $c = config(); $m = new PHPMailer\PHPMailer\PHPMailer(true);
  $m->isSMTP(); $m->Host = $c['mail_host']; $m->Port = (int)$c['mail_port']; $m->Timeout = 15; $m->CharSet = 'UTF-8';
  $m->SMTPAuth = true; $m->Username = $c['mail_user']; $m->Password = $c['mail_password'];
  $m->SMTPSecure = $m->Port === 465 ? 'ssl' : 'tls';
  if (!empty($c['mail_plain_for_tests'])) { $m->SMTPSecure = ''; $m->SMTPAutoTLS = false; $m->SMTPAuth = false; }
  $m->setFrom($c['mail_user'], 'Critical Raw Materials Platform'); $m->addReplyTo($c['contact'], 'Critical Raw Materials Platform');
  $m->Hostname = parse_url($c['site'], PHP_URL_HOST); $m->XMailer = ' '; $m->addCustomHeader('Auto-Submitted', 'auto-generated');
  return $m;
}
function send(string $to, string $kind, string $link = ''): void {      // the words and the look are in email.php
  global $later;
  $later[] = function () use ($to, $kind, $link) {
    limit('mails', 'all', (int)(config()['mails_a_day'] ?? 90), 86400, 'The daily limit of messages is reached.');
    require_once __DIR__ . '/email.php'; $c = config(); $t = email_text($kind, $link ?: $c['site'] . '/#account', $c); [$html, $text] = email_parts($t, $c);
    $m = mailer(); $m->addAddress($to); $m->Subject = $t['subject']; $m->isHTML(true); $m->Body = $html; $m->AltBody = $text; $m->Encoding = 'quoted-printable'; $m->send();
  };
}
function room_for_mail(): void {     // say it before promising a message that cannot leave
  $k = hash_hmac('sha256', 'mails|all', secret());
  if ((int)q('SELECT COUNT(*) FROM attempts WHERE k = ? AND at > ?', [$k, now(-86400)])->fetchColumn() >= (int)(config()['mails_a_day'] ?? 90)) stop('The site has sent all the messages it may send today. Please try again tomorrow.', 503);
}
function link_for(string $user, string $kind, int $seconds): string {
  q('DELETE FROM tokens WHERE user_id = ? AND kind = ?', [$user, $kind]);
  $t = bin2hex(random_bytes(32)); q('INSERT INTO tokens (hash, user_id, kind, expires_at) VALUES (?, ?, ?, ?)', [hash('sha256', $t), $user, $kind, now($seconds)]);
  return config()['site'] . "/#account-$kind-$t";
}
function use_token(string $t, string $kind): string {
  if (!preg_match('/^[a-f0-9]{64}$/', $t)) stop('This link is not complete. Copy the whole link from the message.');
  $h = hash('sha256', $t); $u = q('SELECT user_id FROM tokens WHERE hash = ? AND kind = ? AND expires_at > ?', [$h, $kind, now()])->fetchColumn();
  if (!$u || q('DELETE FROM tokens WHERE hash = ?', [$h])->rowCount() !== 1) stop('This link was already used or is too old. Please ask for a new one.');
  return $u;
}

/* ---------- people ---------- */
function algo(): string|int { return defined('PASSWORD_ARGON2ID') ? PASSWORD_ARGON2ID : PASSWORD_BCRYPT; }
function algo_options(): array { return defined('PASSWORD_ARGON2ID') ? ['memory_cost' => 19456, 'time_cost' => 2, 'threads' => 1] : ['cost' => 12]; }
function good_password(string $p, string $email = '', string $name = ''): void {
  if (mb_strlen($p) < 10) stop('Choose a password with at least 10 characters.');
  if (strlen($p) > 72) stop('Choose a password with at most 72 characters.');
  $l = mb_strtolower($p);
  if (count(array_unique(mb_str_split($l))) < 5 || preg_match('/^(password|contrase|qwerty|12345|abcdef|iloveyou)/', $l)) stop('This password is too easy to guess. Choose another one.');
  foreach ([strstr($email, '@', true) ?: '', $name] as $x) if (mb_strlen($x) > 3 && str_contains($l, mb_strtolower($x))) stop('The password must not contain your name or email.');
}
function good_email(string $e): string { $e = mb_strtolower(trim($e)); if (strlen($e) > 190 || !filter_var($e, FILTER_VALIDATE_EMAIL)) stop('Check the email address.'); return $e; }
function good_name(string $n): string {
  $n = trim(preg_replace('/\s+/u', ' ', $n) ?? '');
  if (mb_strlen($n) < 2 || mb_strlen($n) > 60 || preg_match('/[\p{C}<>]/u', $n) || preg_match('~https?:|www\.~i', $n)) stop('Write a name of 2 to 60 characters.');
  return $n;
}
function me(): ?array {
  static $m = false;
  if ($m === false) {
    $t = (string)($_COOKIE[COOKIE] ?? ''); $m = null;
    if (preg_match('/^[a-f0-9]{64}$/', $t)) $m = q('SELECT u.* FROM sessions s JOIN users u ON u.id = s.user_id WHERE s.hash = ? AND s.expires_at > ? AND u.is_blocked = 0 AND u.confirmed_at IS NOT NULL', [hash('sha256', $t), now()])->fetch() ?: null;
  }
  return $m;
}
function need(): array { return me() ?? stop('Please log in first.', 401); }
function need_admin(): array { $m = need(); if (!$m['is_admin']) stop('Only the owner of the site can do this.', 403); return $m; }
function cookie(string $v, int $expires): void { setcookie(COOKIE, $v, ['expires' => $expires, 'path' => '/', 'secure' => str_starts_with(config()['site'], 'https://'), 'httponly' => true, 'samesite' => 'Lax']); }
function card(?array $u): ?array { return $u ? ['id' => $u['id'], 'name' => $u['name'], 'email' => $u['email'], 'admin' => (bool)$u['is_admin'], 'newsletter' => (bool)$u['newsletter'], 'since' => $u['created_at']] : null; }
function make_real(string $id): void { q('UPDATE users SET confirmed_at = COALESCE(confirmed_at, ?), is_admin = IF(email = ?, 1, is_admin) WHERE id = ?', [now(), mb_strtolower(trim(config()['admin_email'])), $id]); }
function open_session(string $id): array {
  q('DELETE FROM sessions WHERE hash = ?', [hash('sha256', (string)($_COOKIE[COOKIE] ?? ''))]);
  $t = bin2hex(random_bytes(32)); q('INSERT INTO sessions (hash, user_id, expires_at) VALUES (?, ?, ?)', [hash('sha256', $t), $id, now(SESSION_DAYS * 86400)]); cookie($t, time() + SESSION_DAYS * 86400);
  return card(q('SELECT * FROM users WHERE id = ?', [$id])->fetch());
}
function same_password(array $u, string $p): void { limit('password', $u['id'], 10, 900); if (!password_verify($p, $u['password'])) stop('The current password is not right.', 403); }
function topic(string $t): string { if (!preg_match('/^[a-z0-9-]{1,80}$/', $t)) stop('Unknown page.'); return $t; }

/* ---------- actions ---------- */
$GETS = [
  'session' => function (array $in): array {
    $open = !filled();
    if ($open) try { db(); } catch (Throwable $e) { error_log('CRMP: ' . $e->getMessage()); $open = false; }
    if (!$open) return ['open' => false];
    $c = config(); tidy();
    return ['open' => true, 'user' => card(me()), 'owner' => $c['owner'], 'contact' => $c['contact'], 'notice' => NOTICE];
  },
  'comments' => function (array $in): array {
    $m = me(); $t = isset($in['topic']) ? topic((string)$in['topic']) : null; $id = $m['id'] ?? '';
    $L = q('SELECT c.id, c.topic, c.body, c.status, c.created_at, c.user_id, u.name FROM comments c JOIN users u ON u.id = c.user_id WHERE ' . ($t !== null ? 'c.topic = ? AND ' : '') . "u.is_blocked = 0 AND (c.status = 'shown' OR (c.user_id = ? AND c.status = 'waiting')) ORDER BY c.id DESC LIMIT " . ($t !== null ? 200 : 30), $t !== null ? [$t, $id] : [$id])->fetchAll();
    $out = ['comments' => array_map(fn($c) => ['id' => (int)$c['id'], 'topic' => $c['topic'], 'text' => $c['body'], 'name' => $c['name'], 'at' => $c['created_at'], 'mine' => $c['user_id'] === $id, 'waiting' => $c['status'] === 'waiting'], $L)];
    if ($t !== null) { $out['likes'] = (int)q('SELECT COUNT(*) FROM likes WHERE topic = ?', [$t])->fetchColumn(); $out['liked'] = $m && (bool)q('SELECT 1 FROM likes WHERE topic = ? AND user_id = ?', [$t, $id])->fetchColumn(); }
    return $out;
  },
  'mine' => function (array $in): array {        // everything the site holds about the person, also used for the download
    $m = need(); $id = $m['id'];
    return ['account' => card($m) + ['agreed_to_notice' => $m['notice_version'], 'agreed_at' => $m['consent_at'], 'newsletter_at' => $m['newsletter_at']],
      'comments' => q('SELECT id, topic, body, status, created_at FROM comments WHERE user_id = ? ORDER BY id DESC', [$id])->fetchAll(), 'likes' => q('SELECT topic FROM likes WHERE user_id = ? ORDER BY topic', [$id])->fetchAll(PDO::FETCH_COLUMN)];
  },
  'queue' => function (array $in): array {
    need_admin();
    return ['comments' => q("SELECT c.id, c.topic, c.body, c.status, c.created_at, c.user_id, u.name, (SELECT COUNT(*) FROM reports r WHERE r.comment_id = c.id) AS reports FROM comments c JOIN users u ON u.id = c.user_id WHERE u.is_blocked = 0 AND (c.status = 'waiting' OR (c.status = 'shown' AND EXISTS (SELECT 1 FROM reports r WHERE r.comment_id = c.id))) ORDER BY c.id LIMIT 100")->fetchAll(),
      'people' => (int)q('SELECT COUNT(*) FROM users WHERE confirmed_at IS NOT NULL')->fetchColumn(), 'newsletter' => q('SELECT email, name, newsletter_at FROM users WHERE newsletter = 1 AND is_blocked = 0 AND confirmed_at IS NOT NULL ORDER BY newsletter_at')->fetchAll()];
  },
  'check' => function (array $in): array {       // for the person who sets up the site: says what works, never a value
    $empty = config() ? filled() : null; $r = ['php' => version_compare(PHP_VERSION, '8.2', '>=') ? 'works' : 'needs version 8.2 or newer', 'settings' => $empty === null ? 'the file api/config.php is missing' : ($empty ? 'still empty: ' . implode(', ', $empty) : 'complete')];
    if ($empty !== []) return ['check' => $r];
    try { db(); $r['database'] = 'works'; } catch (Throwable $e) { error_log('CRMP: ' . $e->getMessage()); $r['database'] = 'does not answer. Check name, user and password of the database.'; return ['check' => $r]; }
    limit('check', ip(), 10, 3600); limit('check', 'all', 30, 3600);
    try { $m = mailer(); $ok = $m->smtpConnect(); $m->smtpClose(); $r['email'] = $ok ? 'works' : 'does not answer'; } catch (Throwable $e) { error_log('CRMP: ' . $e->getMessage()); $r['email'] = 'does not answer. Check address and password of the mailbox.'; }
    return ['check' => $r];
  },
];
$POSTS = [
  'register' => function (array $in): array {
    $email = good_email((string)($in['email'] ?? '')); $name = good_name((string)($in['name'] ?? '')); $p = (string)($in['password'] ?? ''); good_password($p, $email, $name);
    if (($in['agree'] ?? false) !== true) stop('Please read the privacy notice and tick the box.');
    if (($in['website'] ?? '') !== '') return [];                    // a field that people do not see, only filled by programs
    limit('register', ip(), 6, 3600); limit('register', $email, 3, 3600); room_for_mail();
    $hash = password_hash($p, algo(), algo_options());                 // also when the address exists, so the time is the same
    $u = q('SELECT * FROM users WHERE email = ?', [$email])->fetch();
    if ($u && $u['confirmed_at']) { send($email, 'exists'); return []; }
    $news = ($in['newsletter'] ?? false) === true ? 1 : 0;
    if ($u) { $id = $u['id']; q('UPDATE users SET name = ?, password = ?, newsletter = ?, newsletter_at = ?, consent_at = ?, notice_version = ? WHERE id = ? AND confirmed_at IS NULL', [$name, $hash, $news, $news ? now() : null, now(), NOTICE, $id]); }
    else { $id = bin2hex(random_bytes(8)); q('INSERT INTO users (id, email, name, password, newsletter, newsletter_at, consent_at, notice_version, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)', [$id, $email, $name, $hash, $news, $news ? now() : null, now(), NOTICE, now()]); }
    send($email, 'confirm', link_for($id, 'confirm', 86400));
    return [];
  },
  'confirm' => function (array $in): array {
    // the password is asked again, so a stranger who typed your address with their own password gets nothing when you open the link
    limit('token', ip(), 30, 3600); $t = (string)($in['token'] ?? '');
    $u = q("SELECT u.* FROM tokens t JOIN users u ON u.id = t.user_id WHERE t.hash = ? AND t.kind = 'confirm' AND t.expires_at > ? AND u.is_blocked = 0", [hash('sha256', $t), now()])->fetch();
    if (!$u) stop('This link was already used or is too old. Log in, and you get a new one.');
    if (!password_verify(substr((string)($in['password'] ?? ''), 0, 200), $u['password'])) stop('The password is not right. If you do not remember it, choose a new one with "I forgot my password".', 403);
    use_token($t, 'confirm'); make_real($u['id']); return ['user' => open_session($u['id'])];
  },
  'login' => function (array $in): array {
    $email = mb_strtolower(trim((string)($in['email'] ?? ''))); $p = substr((string)($in['password'] ?? ''), 0, 200);
    limit('login', ip(), 30, 900); limit('login', $email . '|' . ip(), 10, 900); limit('login', $email, 60, 900);
    $u = q('SELECT * FROM users WHERE email = ?', [$email])->fetch();
    $ok = password_verify($p, $u ? $u['password'] : password_hash('no such person', algo(), algo_options()));
    if (!$u || !$ok || $u['is_blocked']) stop('The email or the password is not right.', 401);
    if (!$u['confirmed_at']) { room_for_mail(); limit('confirm', $email, 3, 3600, 'Your email is not confirmed yet. Look for our message, also in the spam folder.'); send($email, 'confirm', link_for($u['id'], 'confirm', 86400)); stop('Your email is not confirmed yet. We have sent you a new link.', 403); }
    if (password_needs_rehash($u['password'], algo(), algo_options())) q('UPDATE users SET password = ? WHERE id = ?', [password_hash($p, algo(), algo_options()), $u['id']]);
    return ['user' => open_session($u['id'])];
  },
  'logout' => function (array $in): array { q('DELETE FROM sessions WHERE hash = ?', [hash('sha256', (string)($_COOKIE[COOKIE] ?? ''))]); cookie('', 1); return []; },
  'forgot' => function (array $in): array {
    $email = good_email((string)($in['email'] ?? '')); limit('forgot', ip(), 10, 3600); limit('forgot', $email, 3, 3600); room_for_mail();
    $u = q('SELECT * FROM users WHERE email = ? AND is_blocked = 0', [$email])->fetch();
    if ($u) send($email, 'reset', link_for($u['id'], 'reset', 3600));
    return [];
  },
  'reset' => function (array $in): array {
    limit('token', ip(), 30, 3600); $p = (string)($in['password'] ?? ''); good_password($p); $id = use_token((string)($in['token'] ?? ''), 'reset');
    q('UPDATE users SET password = ? WHERE id = ?', [password_hash($p, algo(), algo_options()), $id]); make_real($id); q('DELETE FROM sessions WHERE user_id = ?', [$id]); q('DELETE FROM tokens WHERE user_id = ?', [$id]);
    send(q('SELECT email FROM users WHERE id = ?', [$id])->fetchColumn(), 'changed'); return [];
  },
  'password' => function (array $in): array {
    $m = need(); same_password($m, (string)($in['current'] ?? '')); $p = (string)($in['password'] ?? ''); good_password($p, $m['email'], $m['name']);
    q('UPDATE users SET password = ? WHERE id = ?', [password_hash($p, algo(), algo_options()), $m['id']]); q('DELETE FROM sessions WHERE user_id = ? AND hash <> ?', [$m['id'], hash('sha256', $_COOKIE[COOKIE])]);
    send($m['email'], 'changed'); return [];
  },
  'profile' => function (array $in): array {
    $m = need(); $n = good_name((string)($in['name'] ?? '')); $w = ($in['newsletter'] ?? false) === true ? 1 : 0;
    q('UPDATE users SET name = ?, newsletter_at = IF(newsletter = ?, newsletter_at, IF(? = 1, ?, NULL)), newsletter = ? WHERE id = ?', [$n, $w, $w, now(), $w, $m['id']]);
    return ['user' => card(q('SELECT * FROM users WHERE id = ?', [$m['id']])->fetch())];
  },
  'delete' => function (array $in): array { $m = need(); same_password($m, (string)($in['current'] ?? '')); q('DELETE FROM users WHERE id = ?', [$m['id']]); cookie('', 1); return []; },
  'comment' => function (array $in): array {
    $m = need(); $t = topic((string)($in['topic'] ?? '')); $x = trim(str_replace("\r\n", "\n", (string)($in['text'] ?? '')));
    if ($x === '' || !mb_check_encoding($x, 'UTF-8')) stop('Write something first.'); if (mb_strlen($x) > 3000) stop('A comment can have at most 3,000 characters.');
    limit('comment', $m['id'], 20, 3600);
    $r = config()['moderation'] ?? 'first'; $free = $m['is_admin'] || $r === 'none' || ($r === 'first' && q("SELECT 1 FROM comments WHERE user_id = ? AND status = 'shown' LIMIT 1", [$m['id']])->fetchColumn());
    q('INSERT INTO comments (user_id, topic, body, status, created_at) VALUES (?, ?, ?, ?, ?)', [$m['id'], $t, $x, $free ? 'shown' : 'waiting', now()]);
    if (!$free) { try { limit('tell-owner', 'all', 1, 43200); send(config()['contact'], 'waiting'); } catch (Stop) {} }
    return ['waiting' => !$free];
  },
  'uncomment' => function (array $in): array { $m = need(); q('DELETE FROM comments WHERE id = ? AND user_id = ?', [(int)($in['id'] ?? 0), $m['id']]); return []; },
  'like' => function (array $in): array {
    $m = need(); $t = topic((string)($in['topic'] ?? '')); limit('like', $m['id'], 120, 3600);
    if (($in['on'] ?? false) === true) q('INSERT IGNORE INTO likes (user_id, topic) VALUES (?, ?)', [$m['id'], $t]); else q('DELETE FROM likes WHERE user_id = ? AND topic = ?', [$m['id'], $t]); return [];
  },
  'report' => function (array $in): array { $m = need(); limit('report', $m['id'], 20, 3600); q("INSERT IGNORE INTO reports (comment_id, user_id) SELECT id, ? FROM comments WHERE id = ? AND status = 'shown'", [$m['id'], (int)($in['id'] ?? 0)]); return []; },
  'moderate' => function (array $in): array {
    $a = need_admin(); $id = (int)($in['id'] ?? 0); $w = $in['what'] ?? '';
    if ($w === 'show') { q("UPDATE comments SET status = 'shown' WHERE id = ?", [$id]); q('DELETE FROM reports WHERE comment_id = ?', [$id]); }
    elseif ($w === 'hide') q("UPDATE comments SET status = 'hidden' WHERE id = ?", [$id]);
    elseif ($w === 'block') { $u = q('SELECT user_id FROM comments WHERE id = ?', [$id])->fetchColumn(); if ($u === $a['id']) stop('This is your own account.'); q('UPDATE users SET is_blocked = 1 WHERE id = ?', [$u]); q('DELETE FROM sessions WHERE user_id = ?', [$u]); }
    else stop('Unknown choice.'); return [];
  },
];

/* ---------- one request ---------- */
try {
  $a = (string)($_GET['a'] ?? '');
  if ($_SERVER['REQUEST_METHOD'] === 'GET' && isset($GETS[$a])) {
    if ($a !== 'session' && $a !== 'check' && filled()) stop('The log in is not open.', 503);
    answer(['ok' => true] + $GETS[$a]($_GET));
  }
  if ($_SERVER['REQUEST_METHOD'] !== 'POST' || !isset($POSTS[$a])) stop('Unknown request.', 404);
  if (filled()) stop('The log in is not open.', 503);
  $o = $_SERVER['HTTP_ORIGIN'] ?? ''; $s = parse_url(config()['site']); $mine = $s['scheme'] . '://' . $s['host'] . (isset($s['port']) ? ':' . $s['port'] : '');
  if (($_SERVER['HTTP_X_CRMP'] ?? '') !== '1' || $o !== $mine) stop('This request does not come from the site.', 403);
  if ((int)($_SERVER['CONTENT_LENGTH'] ?? 0) > 30000) stop('This is too long.', 413);
  $in = json_decode(file_get_contents('php://input', false, null, 0, 30001), true, 4); if (!is_array($in)) stop('The request could not be read.');
  answer(['ok' => true] + $POSTS[$a]($in));
} catch (Stop $e) { answer(['ok' => false, 'error' => $e->getMessage()], $e->getCode() ?: 400); }
catch (Throwable $e) { error_log('CRMP: ' . $e->getMessage()); answer(['ok' => false, 'error' => 'Something went wrong on the server. Please try again later.'], 500); }
