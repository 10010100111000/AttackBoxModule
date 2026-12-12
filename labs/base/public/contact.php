<?php
// Local contact mailbox for the BASE public landing page. No email is sent.
header('Cache-Control: no-store');
if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    header('Allow: POST');
    http_response_code(405);
    $status = array('success' => false, 'message' => 'Use the contact form to submit a message.');
} else {
    // Reject non-string form values before trimming or measuring them.
    $name = isset($_POST['name']) && is_string($_POST['name']) ? trim($_POST['name']) : '';
    $email = isset($_POST['email']) && is_string($_POST['email']) ? trim($_POST['email']) : '';
    $subject = isset($_POST['subject']) && is_string($_POST['subject']) ? trim($_POST['subject']) : '';
    $message = isset($_POST['message']) && is_string($_POST['message']) ? trim($_POST['message']) : '';

    if ($name === '' || strlen($name) > 120 ||
        strlen($email) > 254 || !filter_var($email, FILTER_VALIDATE_EMAIL) ||
        $subject === '' || strlen($subject) > 160 ||
        $message === '' || strlen($message) > 4000) {
        http_response_code(422);
        $status = array('success' => false, 'message' => 'Check your name, email, subject and message before sending.');
    } else {
        $record = json_encode(array(
            'id' => bin2hex(random_bytes(8)),
            'created_at' => gmdate('c'),
            'name' => $name,
            'email' => $email,
            'subject' => $subject,
            'message' => $message
        ), JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
        $written = $record !== false ? @file_put_contents('/var/lib/base/contact-messages.jsonl', $record . "\n", FILE_APPEND | LOCK_EX) : false;
        if ($written === false) {
            http_response_code(503);
            $status = array('success' => false, 'message' => 'Message storage is unavailable. Please try again.');
        } else {
            $status = array('success' => true, 'message' => 'Message received and saved.');
        }
    }
}

if (stripos((string)($_SERVER['HTTP_ACCEPT'] ?? ''), 'application/json') !== false) {
    header('Content-Type: application/json; charset=utf-8');
    echo json_encode($status);
    exit;
}
header('Content-Type: text/html; charset=utf-8');
?>
<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Contact BASE</title><link rel="stylesheet" href="/assets/vendor/bootstrap/css/bootstrap.min.css"></head>
<body class="bg-light"><main class="container py-5">
<section class="card shadow-sm p-4 mx-auto" style="max-width:620px">
<h1><?= $status['success'] ? 'Message received' : 'Unable to submit' ?></h1>
<p><?= htmlspecialchars($status['message'], ENT_QUOTES, 'UTF-8') ?></p>
<p><a href="/#contact">Return to the contact page</a></p></section></main></body></html>
