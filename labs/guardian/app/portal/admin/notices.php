<?php
require_once __DIR__ . '/../includes/auth.php';
require_once __DIR__ . '/../includes/layout.php';
require_once __DIR__ . '/../config/db.php';
require_once __DIR__ . '/../config/csrf-tokens.php';
requireRole(['admin']);
$token = bin2hex(random_bytes(16));
add_token_to_pool($token);
if ($_SERVER['REQUEST_METHOD'] === 'POST' && isset($_POST['approve'])) {
    if (!is_valid_token((string) ($_POST['csrf_token'] ?? ''))) {
        http_response_code(403);
        exit('Invalid CSRF token');
    }
    $stmt = $pdo->prepare("UPDATE notices SET status='approved' WHERE notice_id=?");
    $stmt->execute([(int) $_POST['approve']]);
    header('Location: /admin/notices.php');
    exit;
}
$status = (string) ($_GET['status'] ?? 'pending');
if (!in_array($status, ['pending','approved','rejected'], true)) {
    $status = 'pending';
}
$stmt = $pdo->prepare('SELECT n.notice_id,n.title,n.content,n.reference_link,n.status,n.created_at,u.full_name FROM notices n JOIN users u ON u.user_id=n.created_by WHERE n.status=? ORDER BY n.created_at');
$stmt->execute([$status]);
$rows = $stmt->fetchAll();
renderHeader('Notice Review');
?>
<div class="page-heading"><p class="eyebrow">ADMINISTRATION</p><h1>Notice Review</h1><p>Review submitted reference material before publication.</p></div>
<div class="report-nav">
<a href="/admin/notices.php?status=pending">Pending</a>
<a href="/admin/notices.php?status=approved">Approved</a>
<a href="/admin/notices.php?status=rejected">Rejected</a>
</div>
<section class="panel">
<?php foreach ($rows as $row): ?>
<article class="notice-card">
<h2><?= e($row['title']) ?></h2><p><?= e($row['content']) ?></p><small>Submitted by <?= e($row['full_name']) ?> · <?= e($row['created_at']) ?></small>
<p><a data-review-link data-notice-id="<?= e($row['notice_id']) ?>" href="<?= e($row['reference_link']) ?>">Review reference</a></p>
<?php if ($status === 'pending'): ?>
<form method="post" data-notice-id="<?= e($row['notice_id']) ?>"><input type="hidden" name="csrf_token" value="<?= e($token) ?>"><button name="approve" value="<?= e($row['notice_id']) ?>" type="submit">Approve notice</button></form>
<?php else: ?>
<p class="muted">Status: <?= e($row['status']) ?></p>
<?php endif; ?>
</article>
<?php endforeach; ?>
<?php if (!$rows): ?><p>No <?= e($status) ?> notices.</p><?php endif; ?>
</section>
<?php renderFooter(); ?>
