<?php
require __DIR__.'/_layout.php';
$errors = [];
$sent = false;
$name = isset($_POST['name']) ? trim((string) $_POST['name']) : '';
$email = isset($_POST['email']) ? trim((string) $_POST['email']) : '';
$message = isset($_POST['message']) ? trim((string) $_POST['message']) : '';
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    if ($name === '' || mb_strlen($name) > 100) $errors[] = 'Enter a name (up to 100 characters).';
    if (!filter_var($email, FILTER_VALIDATE_EMAIL) || strlen($email) > 254) $errors[] = 'Enter a valid email address.';
    if (mb_strlen($message) < 10 || mb_strlen($message) > 2000) $errors[] = 'Your message must be between 10 and 2000 characters.';
    if (!$errors) {
        $data = json_encode(['date' => gmdate('c'), 'name' => $name, 'email' => $email, 'message' => $message], JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
        $path = '/var/lib/boardlight/contacts/messages.jsonl';
        if ($data === false || file_put_contents($path, $data."\n", FILE_APPEND | LOCK_EX) === false) {
            http_response_code(503);
            $errors[] = 'Your message could not be stored. Please try again.';
        } else {
            $sent = true;
            $name = $email = $message = '';
        }
    } else {
        http_response_code(422);
    }
}
function safevalue($value) { return htmlspecialchars($value, ENT_QUOTES, 'UTF-8'); }
boardlight_start('Contact', 'contact.php');
?>
<section class="page-hero"><div class="frame"><span class="eyebrow">GET IN TOUCH</span><h1>Let's talk security.</h1><p>Have a question about our services? Send a message and the team will review your inquiry.</p></div></section>
<section class="section"><div class="frame contact-grid"><div><h2>Contact BoardLight</h2><p>Reach our team with details about your organization, systems, or project.</p><div class="contact-note"><strong>Email</strong><p>info@boardlight.trytopwn.test</p><strong>Office</strong><p>Remote consulting team</p></div><p class="fine-print">This demonstration stores inquiries locally. External email delivery is not configured.</p></div>
<div class="form-panel">
<?php if ($sent): ?><div class="notice success" role="status">Thank you. Your inquiry has been saved for review.</div><?php endif; ?>
<?php if ($errors): ?><div class="notice error" role="alert"><?php foreach ($errors as $error) echo '<p>'.safevalue($error).'</p>'; ?></div><?php endif; ?>
<form method="post" action="/contact.php"><label for="name">Full name</label><input id="name" name="name" required maxlength="100" value="<?=safevalue($name)?>">
<label for="email">Email address</label><input id="email" name="email" type="email" required maxlength="254" value="<?=safevalue($email)?>">
<label for="message">How can we help?</label><textarea id="message" name="message" rows="6" required minlength="10" maxlength="2000"><?=safevalue($message)?></textarea>
<button type="submit" class="button primary">Send inquiry</button></form></div></div></section>
<?php boardlight_end(); ?>
