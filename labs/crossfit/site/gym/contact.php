<?php
require __DIR__ . '/common.php';
$notice = '';
$error = '';
if (($_SERVER['REQUEST_METHOD'] ?? 'GET') === 'POST') {
    $name = trim($_POST['name'] ?? '');
    $email = trim($_POST['email'] ?? '');
    $subject = trim($_POST['subject'] ?? '');
    $body = trim($_POST['message'] ?? '');
    if ($name === '' || !filter_var($email, FILTER_VALIDATE_EMAIL) || $subject === '' || $body === '') {
        $error = 'Please complete all fields with a valid email address.';
    } else {
        $stmt = $db->prepare('INSERT INTO contact_messages (name,email,subject,message) VALUES (?,?,?,?)');
        $stmt->bind_param('ssss', $name, $email, $subject, $body);
        $stmt->execute();
        $notice = 'Thanks. Your message has been saved and the front desk will follow up.';
    }
}
site_header('Contact the club', 'contact');
?>
<section class="page-hero"><div class="eyebrow">Talk to the team</div><h1>Come by and say hello.</h1><p>Ask about a first session, membership options or the weekly programme.</p></section>
<section class="content"><div class="split"><div><h2>Find the club</h2><p>18 Foundry Lane<br>Ironbridge District</p><p>Monday–Friday 06:00–22:00<br>Saturday–Sunday 08:00–18:00</p><p>hello@ironpulse.trytopwn.test</p></div><form class="form-card" method="post"><h2>Send a message</h2><?php if ($notice): ?><div class="notice" role="status"><?= h($notice) ?></div><?php endif; ?><?php if ($error): ?><div class="notice error" role="alert"><?= h($error) ?></div><?php endif; ?><div class="field"><label for="contact-name">Name</label><input id="contact-name" name="name" required maxlength="120"></div><div class="field"><label for="contact-email">Email</label><input id="contact-email" type="email" name="email" required maxlength="255"></div><div class="field"><label for="contact-subject">Subject</label><input id="contact-subject" name="subject" required maxlength="180"></div><div class="field"><label for="contact-message">Message</label><textarea id="contact-message" name="message" required></textarea></div><button class="button">Send message</button></form></div></section>
<?php site_footer(); ?>
