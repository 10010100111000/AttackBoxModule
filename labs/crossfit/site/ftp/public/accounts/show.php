<?php
require __DIR__ . '/../bootstrap.php';
$id = (int)($_GET['id'] ?? 0);
$stmt = ftp_db()->prepare('SELECT id,username,created_at FROM accounts WHERE id=? AND username <> "ftpadm"');
$stmt->execute([$id]);
$account = $stmt->fetch();
if (!$account) { http_response_code(404); exit('Account not found.'); }
portal_header('FTP account');
?>
<h1>Account details</h1>
<p><strong>Username:</strong> <?= htmlspecialchars($account['username'], ENT_QUOTES, 'UTF-8') ?></p>
<p><strong>Created:</strong> <?= htmlspecialchars($account['created_at'], ENT_QUOTES, 'UTF-8') ?></p>
<a href="/accounts">Back to accounts</a>
<?php portal_footer(); ?>
