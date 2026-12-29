<?php
/* The look of the messages: one design for all, with a plain text version. No remote image, no tracking.
   $m: subject, title, why (one sentence), lines (list of texts), button, link, small (list of texts) */
declare(strict_types=1);

function email_parts(array $m, array $c): array {
  $e = fn(string $s): string => htmlspecialchars($s, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
  $site = $c['site']; $host = preg_replace('~^https?://~', '', $site); $contact = $c['contact']; $owner = $c['owner'];
  $foot = "You receive this message because $m[why]";
  $who = "The Critical Raw Materials Platform (CRMP) is an open research platform by $owner.";

  $text = "CRITICAL RAW MATERIALS PLATFORM\n$host\n\n$m[title]\n\nHello,\n\n" . implode("\n\n", $m['lines']) . "\n\n"
    . (isset($m['link']) ? "$m[button]:\n$m[link]\n\n" : '') . implode("\n\n", $m['small']) . "\n\nQuestions? Write to $contact\n\n--\n$foot\n$who\n$site\nPrivacy notice: $site/#privacy\n";

  $font = "font-family:Archivo,Arial,Helvetica,sans-serif;";
  $p = fn(string $s, string $x = ''): string => "<p style=\"margin:0 0 16px;$font" . "font-size:16px;line-height:1.55;color:#14172b;$x\">$s</p>";
  $button = isset($m['link']) ? '<table role="presentation" cellpadding="0" cellspacing="0" border="0" style="margin:8px 0 24px"><tr><td bgcolor="#1b2fa3" style="border-radius:6px"><a href="' . $e($m['link']) . "\" style=\"display:inline-block;padding:14px 26px;$font" . 'font-size:16px;font-weight:bold;color:#ffffff;text-decoration:none">' . $e($m['button']) . '</a></td></tr></table>'
    . $p('If the button does not work, copy this address into your browser:<br><a href="' . $e($m['link']) . '" style="color:#1b2fa3;word-break:break-all">' . $e($m['link']) . '</a>', 'font-size:14px;color:#4a4f68;') : '';
  $html = '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light"><title>' . $e($m['subject']) . '</title></head>'
    . '<body style="margin:0;padding:0;background:#f1eefa"><div style="display:none;max-height:0;overflow:hidden">' . $e($m['lines'][0]) . '</div>'
    . '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="#f1eefa"><tr><td align="center" style="padding:28px 12px">'
    . '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="max-width:580px;background:#ffffff;border-radius:8px">'
    . "<tr><td bgcolor=\"#1b2fa3\" style=\"padding:22px 32px;border-radius:8px 8px 0 0;$font" . 'color:#ffffff"><span style="font-size:24px;font-weight:bold">CRMP</span><br><span style="font-size:15px">Critical Raw Materials Platform</span></td></tr>'
    . "<tr><td style=\"padding:32px 32px 16px\"><h1 style=\"margin:0 0 18px;$font" . 'font-size:26px;line-height:1.25;color:#14172b">' . $e($m['title']) . '</h1>' . $p('Hello,')
    . implode('', array_map(fn($l) => $p($e($l)), $m['lines'])) . $button . implode('', array_map(fn($l) => $p($e($l)), $m['small']))
    . $p('Questions? Write to <a href="mailto:' . $e($contact) . '" style="color:#1b2fa3">' . $e($contact) . '</a>.') . '</td></tr>'
    . "<tr><td style=\"padding:20px 32px 26px;border-top:1px solid #dddce8;$font" . 'font-size:13px;line-height:1.55;color:#4a4f68">' . $e($foot) . '<br><br>' . $e($who)
    . '<br><a href="' . $e($site) . '" style="color:#1b2fa3">' . $e($host) . '</a> &nbsp;·&nbsp; <a href="' . $e($site) . '/#privacy" style="color:#1b2fa3">Privacy notice</a></td></tr></table></td></tr></table></body></html>';
  return [$html, $text];
}

/* the messages themselves */
function email_text(string $kind, string $link, array $c): array {
  $host = preg_replace('~^https?://~', '', $c['site']); $none = 'You do not need to do anything if this was not you.';
  return match ($kind) {
    'confirm' => ['subject' => 'Confirm your email for the Critical Raw Materials Platform', 'title' => 'Confirm your email', 'why' => "this address was used to create an account on $host.",
      'lines' => ["Thank you for joining the Critical Raw Materials Platform. One step is left: confirm that this email is yours.", 'The page will ask for the password you chose. After that you can comment and like.'], 'button' => 'Confirm my email', 'link' => $link,
      'small' => ['This link works for 24 hours and only once.', "Did you not create an account? Then ignore this message. Without your confirmation the account is not opened, and its data are deleted after 7 days."]],
    'reset' => ['subject' => 'Choose a new password for the Critical Raw Materials Platform', 'title' => 'Choose a new password', 'why' => "somebody asked for a new password for this address on $host.",
      'lines' => ['We received a request for a new password for your account.'], 'button' => 'Choose a new password', 'link' => $link,
      'small' => ['This link works for one hour and only once.', 'Did you not ask for this? Then ignore this message. Your password stays the same.']],
    'changed' => ['subject' => 'Your password was changed on the Critical Raw Materials Platform', 'title' => 'Your password was changed', 'why' => "the password of your account on $host was changed.",
      'lines' => ['The password of your account was changed. Your other devices were logged out.'], 'button' => 'Open my account', 'link' => $link, 'small' => ["Was it not you? Choose a new password at once with \"I forgot my password\" on the log in page, and write to us."]],
    'exists' => ['subject' => 'You already have an account on the Critical Raw Materials Platform', 'title' => 'You already have an account', 'why' => "somebody tried to create an account with this address on $host.",
      'lines' => ['Somebody tried to create an account with this address, but you already have one. You can log in with it.'], 'button' => 'Log in', 'link' => $link, 'small' => ['Do you not remember the password? Choose "I forgot my password" on that page.', $none]],
    'waiting' => ['subject' => 'A comment waits for your approval', 'title' => 'A comment waits for your approval', 'why' => "you manage $host.",
      'lines' => ['Somebody wrote a first comment on the platform. Only its author can see it until you approve it.'], 'button' => 'Read the comment', 'link' => $link, 'small' => ['You receive at most two of these messages a day, also when more comments wait.']],
  };
}
