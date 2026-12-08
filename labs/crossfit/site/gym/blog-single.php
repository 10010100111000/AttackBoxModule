<?php
require __DIR__ . '/common.php';
$message = '';
$error = '';

if (($_SERVER['REQUEST_METHOD'] ?? 'GET') === 'POST') {
    $name = trim($_POST['name'] ?? '');
    $email = trim($_POST['email'] ?? '');
    $phone = trim($_POST['phone'] ?? '');
    $body = trim($_POST['message'] ?? '');

    if ($name === '' || !filter_var($email, FILTER_VALIDATE_EMAIL) || $body === '' || strlen($body) > 4000) {
        $error = 'Please complete your name, a valid email address and a message.';
    } elseif (preg_match('/<\s*script\b|on[a-z]+\s*=|javascript\s*:/i', $body)) {
        $ua = (string)($_SERVER['HTTP_USER_AGENT'] ?? '');
        $ip = (string)($_SERVER['REMOTE_ADDR'] ?? 'unknown');
        $stmt = $db->prepare('INSERT INTO security_reports (user_agent, ip_address) VALUES (?, ?)');
        $stmt->bind_param('ss', $ua, $ip);
        $stmt->execute();
        $reportId = (int)$stmt->insert_id;
        $queueFile = '/run/crossfit/queue/' . $reportId . '-' . bin2hex(random_bytes(5)) . '.json';
        $queued = file_put_contents($queueFile, json_encode(['report_id' => $reportId], JSON_UNESCAPED_SLASHES), LOCK_EX);
        if ($queued === false || !chmod($queueFile, 0644)) {
            @unlink($queueFile);
            error_log('IronPulse could not make the review job readable by the review worker.');
            http_response_code(503);
            $error = 'The review service is temporarily unavailable. Please try again later.';
        } else {
            $message = 'A security report containing your request details has been generated for the club review team.';
        }
    } else {
        $stmt = $db->prepare('INSERT INTO comments (name, email, phone, message) VALUES (?, ?, ?, ?)');
        $stmt->bind_param('ssss', $name, $email, $phone, $body);
        $stmt->execute();
        $message = 'Thanks. Your comment has been added for review.';
    }
}

$comments = [];
$result = $db->query('SELECT name, message, created_at FROM comments ORDER BY id DESC LIMIT 12');
if ($result) {
    while ($row = $result->fetch_assoc()) $comments[] = $row;
}

site_header('Why a repeatable warm-up matters', 'journal');
?>
<section class="page-hero"><div class="eyebrow">Training notes · 04 June 2026</div><h1>Why a repeatable warm-up matters.</h1><p>Preparation is not wasted time. It is the bridge between arriving at the gym and doing useful work.</p></section>
<section class="content">
<p>A warm-up should prepare the movements and effort you are about to ask of your body. It does not need to be complicated: raise your temperature, move through the range you will use, and build toward the first working set.</p>
<p>At IronPulse, coaches keep the sequence familiar so members can focus on the session rather than guessing what comes next. If something feels different from one day to the next, tell your coach and adjust the plan.</p>
<h2>Leave a comment</h2>
<?php if ($message !== ''): ?><div class="notice" role="status"><?= h($message) ?></div><?php endif; ?>
<?php if ($error !== ''): ?><div class="notice error" role="alert"><?= h($error) ?></div><?php endif; ?>
<form class="form-card" method="post" action="/blog-single.php">
  <div class="form-grid"><div class="field"><label for="name">Name</label><input id="name" name="name" required maxlength="120"></div><div class="field"><label for="email">Email</label><input id="email" name="email" type="email" required maxlength="255"></div></div>
  <div class="field"><label for="phone">Phone (optional)</label><input id="phone" name="phone" maxlength="40"></div>
  <div class="field"><label for="message">Comment</label><textarea id="message" name="message" required maxlength="4000"></textarea></div>
  <button class="button" type="submit">Submit comment</button>
</form>
<h2>Recent comments</h2>
<?php if (!$comments): ?><p class="muted">Be the first to leave a note on this article.</p><?php else: ?>
<div class="comment-list"><?php foreach ($comments as $comment): ?><article class="comment"><strong><?= h($comment['name']) ?></strong><time><?= h($comment['created_at']) ?></time><p><?= nl2br(h($comment['message'])) ?></p></article><?php endforeach; ?></div>
<?php endif; ?>
</section>
<?php site_footer(); ?>
