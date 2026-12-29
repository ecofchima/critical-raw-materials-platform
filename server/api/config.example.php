<?php
/* Settings of the log in. Copy this file to config.php and fill in the lines marked with <<<.
   config.php holds passwords. Never put it in a public repository. The server never shows its content. */
return [
  // Address of the site, without a slash at the end.
  'site'        => 'https://crm.data204.com',

  // Database: the names you chose in Hostinger, under Bases de datos.
  'db_host'     => 'localhost',
  'db_name'     => '',      // <<< for example u123456789_crmp
  'db_user'     => '',      // <<< for example u123456789_crmp
  'db_password' => '',      // <<<

  // Mailbox that sends the messages "confirm your email" and "new password".
  'mail_host'     => 'smtp.hostinger.com',
  'mail_port'     => 465,
  'mail_user'     => '',    // <<< the full address of the mailbox
  'mail_password' => '',    // <<< the password of the mailbox

  // Who is responsible for the site. Both are printed in the privacy notice.
  'owner'   => '',          // <<< your name
  'contact' => '',          // <<< address that readers can write to

  // The account with this address can approve and hide comments.
  'admin_email' => '',      // <<<

  // 'first': the first comment of a person waits for your approval, later ones appear at once.
  // 'all': every comment waits. 'none': all appear at once.
  'moderation' => 'first',

  // Hostinger allows 100 messages a day on this plan. The site stops before that.
  'mails_a_day' => 90,
];
