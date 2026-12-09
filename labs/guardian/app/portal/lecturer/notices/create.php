<?php
require_once __DIR__ . '/../../includes/auth.php';
require_once __DIR__ . '/../../includes/layout.php';
require_once __DIR__ . '/../../config/db.php';
require_once __DIR__ . '/../../config/csrf-tokens.php';
$token = bin2hex(random_bytes(16));
add_token_to_pool($token);
$user = requireRole(['lecturer','admin']);
$error = '';
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $csrf = (string) ($_POST['csrf_token'] ?? '');
    if (!is_valid_token($csrf)) {
        $error = 'Invalid CSRF token!';
    } else {
        $title = trim((string) ($_POST['title'] ?? ''));
        $content = trim((string) ($_POST['content'] ?? ''));
        $reference = trim((string) ($_POST['reference_link'] ?? ''));
        if ($title === '' || $content === '' || !filter_var($reference, FILTER_VALIDATE_URL)) {
            $error = 'Complete all fields and provide a valid reference URL.';
        } else {
            $stmt = $pdo->prepare("INSERT INTO notices (title,content,reference_link,created_by,status) VALUES (?,?,?,?,'pending')");
            $stmt->execute([$title,$content,$reference,$user['user_id']]);
            header('Location: /lecturer/index.php?notice=pending');
            exit;
        }
    }
}
renderHeader('Create Notice');
?>
<div class="page-heading"><p class="eyebrow">UNIVERSITY ANNOUNCEMENTS</p><h1>Create Notice</h1><p>Notices are reviewed by the university administration before publication.</p></div>
<section class="panel narrow">
<?php if ($error !== ''): ?><?php notice($error,'error'); ?><?php endif; ?>
<form method="post">
<input type="hidden" name="csrf_token" value="<?= e($token) ?>">
<label>Title<input name="title" required></label>
<label>Content<textarea name="content" rows="4" required></textarea></label>
<label>Reference link<input type="url" name="reference_link" placeholder="https://example.org/notice" required></label>
<button type="submit">Submit for approval</button>
</form>
</section>
<?php renderFooter(); ?>
