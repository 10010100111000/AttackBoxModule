<?php
require_once __DIR__ . '/bootstrap.php';
session_start();

if (empty($_SESSION['user'])) {
    http_response_code(403);
    echo 'Forbidden';
    exit;
}

if (isset($_POST['inquiry_id'])) {
    $inquiryId = preg_replace('/[\$<>;|&{}()\[\]\'"]/', '', (string)$_POST['inquiry_id']);
    $contents = shell_exec('cat /var/www/mailroom/inquiries/' . $inquiryId . '.html');
    $start = strpos((string)$contents, '<p class="lead mb-0">');
    if ($start === false) {
        $data = 'Inquiry contents parsing failed';
    } else {
        $end = strpos((string)$contents, '</p>', $start);
        $data = htmlspecialchars(substr((string)$contents, $start + 21, $end - $start - 21), ENT_QUOTES, 'UTF-8');
    }
    staff_page('Inspect Inquiry', '<section class="card"><h1>Inquiry Status</h1><pre>' . $data . '</pre></section>');
    exit;
}

staff_page('Inspect', '
  <section class="card"><h1>Read Inquiries</h1>
    <form method="post"><label>Inquiry ID</label><input name="inquiry_id" required><button type="submit">Search</button></form>
  </section>
  <section class="card"><h2>Check Status</h2><p>Enter the inquiry identifier supplied after submission.</p></section>
');
