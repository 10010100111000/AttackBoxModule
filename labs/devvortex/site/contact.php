<?php
declare(strict_types=1);
header('Content-Type: text/html; charset=utf-8');
$ok = false;
$notice = '';
if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    http_response_code(405);
    $notice = 'Use the contact form to send a message.';
} else {
    $kind = (string)($_POST['kind'] ?? 'contact');
    $email = trim((string)($_POST['email'] ?? ''));
    $name = trim((string)($_POST['name'] ?? ''));
    $phone = trim((string)($_POST['phone'] ?? ''));
    $message = trim((string)($_POST['message'] ?? ''));
    if (!in_array($kind, array('contact', 'newsletter'), true) ||
        !filter_var($email, FILTER_VALIDATE_EMAIL) || strlen($email) > 254 ||
        ($kind === 'contact' && ($name === '' || $message === '' ||
          strlen($name) > 120 || strlen($phone) > 60 || strlen($message) > 4000))) {
        http_response_code(422);
        $notice = 'Check your information and try again.';
    } else {
        $record = json_encode(array('time' => gmdate('c'), 'kind' => $kind,
            'name' => $name, 'email' => $email, 'phone' => $phone,
            'message' => $message), JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE);
        $path = $kind === 'contact' ? '/var/lib/devvortex/messages.jsonl' : '/var/lib/devvortex/subscribers.jsonl';
        $saved = $record !== false ? @file_put_contents($path, $record . "\n", FILE_APPEND | LOCK_EX) : false;
        if ($saved === false) {
            http_response_code(503);
            $notice = 'Your request could not be saved.';
        } else {
            $ok = true;
            $notice = $kind === 'newsletter' ? 'Subscription received.' : 'Message received.';
        }
    }
}
?>
<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>DevVortex - Contact</title><link rel="stylesheet" href="/css/bootstrap.css"></head><body><main class="container p-5"><h1><?= $ok ? 'Thank you' : 'Unable to submit' ?></h1><p><?= htmlspecialchars($notice, ENT_QUOTES, 'UTF-8') ?></p><a href="/contact.html">Back to contact</a> · <a href="/index.html">Home</a></main></body></html>
