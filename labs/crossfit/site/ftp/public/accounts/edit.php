<?php
require __DIR__ . '/../bootstrap.php';
$id = (int)($_GET['id'] ?? 0);
$stmt = ftp_db()->prepare('SELECT id,username FROM accounts WHERE id=? AND username <> "ftpadm"');
$stmt->execute([$id]);
$account = $stmt->fetch();
if (!$account) { http_response_code(404); exit('Account not found.'); }
portal_header('Edit FTP account');
?>
<h1>Reset account password</h1>
<p class="muted"><?= htmlspecialchars($account['username'], ENT_QUOTES, 'UTF-8') ?></p>
<form method="post" action="/accounts/<?= (int)$id ?>/update">
<input type="hidden" name="_token" value="<?= htmlspecialchars(csrf_token(), ENT_QUOTES, 'UTF-8') ?>">
<label for="pass">New password<input id="pass" type="password" name="pass" minlength="8" maxlength="72" required></label>
<button type="submit">Save password</button></form>
<?php portal_footer(); ?>
