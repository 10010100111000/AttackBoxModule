<?php
require __DIR__ . '/../bootstrap.php';
if (($_SERVER['REQUEST_METHOD'] ?? 'GET') === 'POST') {
    require __DIR__ . '/store.php';
    exit;
}
$accounts = ftp_db()->query('SELECT id,username,created_at FROM accounts WHERE username <> "ftpadm" ORDER BY id DESC')->fetchAll();
portal_header('FTP Hosting - Account Management');
?>
<div class="top"><div><h1>IronPulse File Hosting</h1><p class="muted">FTP Hosting - Account Management</p></div><a class="button" href="/accounts/create">Create New Account</a></div>
<?php if (!empty($_GET['created'])): ?><div class="success" role="status">Account created successfully.</div><?php endif; ?>
<table><thead><tr><th>No</th><th>Username</th><th>Creation Date</th><th>Action</th></tr></thead><tbody>
<?php foreach ($accounts as $account): ?>
<tr>
<td><?= (int)$account['id'] ?></td>
<td><?= htmlspecialchars($account['username'], ENT_QUOTES, 'UTF-8') ?></td>
<td><?= htmlspecialchars($account['created_at'], ENT_QUOTES, 'UTF-8') ?></td>
<td><a href="/accounts/<?= (int)$account['id'] ?>">Show</a> · <a href="/accounts/<?= (int)$account['id'] ?>/edit">Edit</a>
<form class="inline" method="post" action="/accounts/<?= (int)$account['id'] ?>/delete"><input type="hidden" name="_token" value="<?= htmlspecialchars(csrf_token(), ENT_QUOTES, 'UTF-8') ?>"><button class="danger" type="submit">Delete</button></form></td>
</tr>
<?php endforeach; ?>
</tbody></table>
<?php portal_footer(); ?>
