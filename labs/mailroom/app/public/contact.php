<?php
require_once '/opt/mailroom/app/bootstrap.php';

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $name = trim((string)($_POST['name'] ?? ''));
    $email = trim((string)($_POST['email'] ?? ''));
    $title = trim((string)($_POST['title'] ?? ''));
    $message = (string)($_POST['message'] ?? '');

    if ($name === '' || !filter_var($email, FILTER_VALIDATE_EMAIL) || $title === '' || $message === '') {
        http_response_code(400);
        mailroom_layout('Contact', '<section class="card"><h1>Inquiry not submitted</h1><p>Please complete all fields with a valid email address.</p></section>');
        exit;
    }

    $id = bin2hex(random_bytes(16));
    mailroom_db()->inquiries->insertOne([
        '_id' => $id,
        'name' => $name,
        'email' => $email,
        'title' => $title,
        'message' => $message,
        'reviewed' => false,
        'createdAt' => new MongoDB\BSON\UTCDateTime()
    ]);

    // The review copy intentionally renders the submitted message as HTML.
    $page = '<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Inquiry ' . $id . '</title></head><body>';
    $page .= '<h1>Inquiry received</h1><p class="lead mb-0">' . $message . '</p>';
    $page .= '<p>Our operations team will review your inquiry.</p></body></html>';
    file_put_contents('/var/www/mailroom/inquiries/' . $id . '.html', $page, LOCK_EX);
    chmod('/var/www/mailroom/inquiries/' . $id . '.html', 0644);

    mailroom_layout('Inquiry Received', '<section class="card"><h1>Thank you</h1><p>Your inquiry has been queued for review.</p><p><a href="/inquiries/' . $id . '.html">Check inquiry status</a></p></section>');
    exit;
}

mailroom_layout('Contact Mailroom', '
  <section class="card"><h1>Contact Support</h1><p>Ask our team about a mail collection, parcel or document delivery.</p>
    <form method="post" action="/contact.php">
      <label>Name</label><input type="text" name="name" required placeholder="Your name">
      <label>Email</label><input type="email" name="email" required placeholder="you@example.com">
      <label>Subject</label><input type="text" name="title" required placeholder="Mail delivery question">
      <label>Message</label><textarea name="message" rows="6" required></textarea>
      <button type="submit">Send Inquiry</button>
    </form>
  </section>
');
