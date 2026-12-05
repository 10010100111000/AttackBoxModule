<?php
declare(strict_types=1);
function respond(string $title, string $message, int $status = 200): void {
    http_response_code($status);
    $safeTitle = htmlspecialchars($title, ENT_QUOTES, 'UTF-8');
    $safeMessage = htmlspecialchars($message, ENT_QUOTES, 'UTF-8');
    echo '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'.$safeTitle.'</title><link rel="stylesheet" href="/assets/site.css"></head><body><header class="topbar"><a href="/index.html">Arrexel\'s Development Site</a></header><main class="wrap"><section class="panel"><h1>'.$safeTitle.'</h1><p>'.$safeMessage.'</p><p><a class="button" href="/contact.html">Back to contact</a> <a href="/index.html">Home</a></p></section></main></body></html>';
}
if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    header('Allow: POST');
    respond('Method not allowed', 'Submit the contact form to send a message.', 405);
    exit;
}
$name = trim((string)($_POST['name'] ?? ''));
$email = trim((string)($_POST['email'] ?? ''));
$message = trim((string)($_POST['message'] ?? ''));
if ($name === '' || mb_strlen($name) > 100 || !filter_var($email, FILTER_VALIDATE_EMAIL) || strlen($email) > 254 || mb_strlen($message) < 10 || mb_strlen($message) > 2000) {
    respond('Check your message', 'Enter a name, valid email address and a message between 10 and 2000 characters.', 422);
    exit;
}
$record = json_encode(['created_at' => gmdate('c'), 'name' => $name, 'email' => $email, 'message' => $message], JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE);
$path = '/var/lib/bashed/contact-messages.jsonl';
if ($record === false || file_put_contents($path, $record . PHP_EOL, FILE_APPEND | LOCK_EX) === false) {
    respond('Message not saved', 'The local message store is unavailable. Please try again later.', 503);
    exit;
}
respond('Message received', 'Your message has been saved locally. No external email has been sent.');
