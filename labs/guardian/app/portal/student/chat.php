<?php
require_once __DIR__ . '/../includes/auth.php';
require_once __DIR__ . '/../includes/layout.php';
require_once __DIR__ . '/../config/db.php';
$user = requireRole(['student','lecturer','admin']);
$pair = $_GET['chat_users'] ?? null;
$messages = [];
$selected = [];
if (is_array($pair) && count($pair) >= 2) {
    $first = (int) ($pair[0] ?? 0);
    $second = (int) ($pair[1] ?? 0);
    $selected = [$first, $second];
    // The selected pair is not checked against the authenticated user's membership.
    $stmt = $pdo->prepare('SELECT m.message_id,m.message,m.created_at,s.username AS sender FROM messages m JOIN users s ON s.user_id=m.sender_id WHERE (m.sender_id=? AND m.receiver_id=?) OR (m.sender_id=? AND m.receiver_id=?) ORDER BY m.created_at,m.message_id');
    $stmt->execute([$first,$second,$second,$first]);
    $messages = $stmt->fetchAll();
}
$contacts = $pdo->query("SELECT user_id,username,full_name,user_role FROM users WHERE status='active' ORDER BY full_name LIMIT 60")->fetchAll();
renderHeader('Messages');
?>
<div class="page-heading"><p class="eyebrow">COMMUNICATIONS</p><h1>Messages</h1><p>View conversations with students and teaching staff.</p></div>
<div class="cards">
<section class="panel"><h2>Conversation</h2>
<?php if ($selected): ?><p class="muted">Conversation between user #<?= e($selected[0]) ?> and user #<?= e($selected[1]) ?>.</p>
<?php foreach ($messages as $message): ?><div class="message"><strong><?= e($message['sender']) ?></strong><p><?= e($message['message']) ?></p><small><?= e($message['created_at']) ?></small></div><?php endforeach; ?>
<?php else: ?><p>Select a contact to view your conversation history.</p><?php endif; ?>
</section>
<section class="panel"><h2>Directory</h2><ul class="directory">
<?php foreach ($contacts as $contact): ?><li><span><strong><?= e($contact['full_name']) ?></strong><small><?= e($contact['username']) ?> · <?= e($contact['user_role']) ?></small></span><a href="/student/chat.php?chat_users[0]=<?= e($user['user_id']) ?>&chat_users[1]=<?= e($contact['user_id']) ?>">Open</a></li><?php endforeach; ?>
</ul></section>
</div>
<?php renderFooter(); ?>
