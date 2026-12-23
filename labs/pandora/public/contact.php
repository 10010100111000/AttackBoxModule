<?php
declare(strict_types=1);
if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    header('Location: /#contact', true, 303);
    exit;
}
$name = trim((string)($_POST['name'] ?? ''));
$email = trim((string)($_POST['email'] ?? ''));
$message = trim((string)($_POST['message'] ?? ''));
if ($name === '' || strlen($name) > 80 || filter_var($email, FILTER_VALIDATE_EMAIL) === false || strlen($email) > 120 || $message === '' || strlen($message) > 1200) {
    http_response_code(400);
    exit('Please provide a valid name, email address and message.');
}
$record = json_encode(['received_at' => date(DATE_ATOM), 'name' => $name, 'email' => $email, 'message' => $message], JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE);
file_put_contents('/var/lib/pandora/public-contact.log', $record . PHP_EOL, FILE_APPEND | LOCK_EX);
?>
<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Message received</title><link rel="stylesheet" href="/assets/site.css"></head><body><main class="intro"><p class="eyebrow">CONTACT</p><h2>Thank you. Your message has been received.</h2><p>Our monitoring team will review your request.</p><p><a class="button primary" href="/#contact">Return to the site</a></p></main></body></html>
