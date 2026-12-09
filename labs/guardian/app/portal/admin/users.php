<?php
require_once __DIR__ . '/../includes/auth.php';
require_once __DIR__ . '/../includes/layout.php';
require_once __DIR__ . '/../config/db.php';
requireRole(['admin']);
$rows = $pdo->query('SELECT user_id,username,full_name,email,user_role,status FROM users ORDER BY user_id')->fetchAll();
renderHeader('User Administration');
?>
<div class="page-heading"><p class="eyebrow">ACCOUNT ADMINISTRATION</p><h1>University Accounts</h1><p><a href="/admin/createuser.php">Create a user</a></p></div>
<section class="panel table-wrap"><table><thead><tr><th>ID</th><th>Username</th><th>Name</th><th>Email</th><th>Role</th><th>Status</th></tr></thead><tbody>
<?php foreach ($rows as $row): ?><tr><td><?= e($row['user_id']) ?></td><td><?= e($row['username']) ?></td><td><?= e($row['full_name']) ?></td><td><?= e($row['email']) ?></td><td><?= e($row['user_role']) ?></td><td><?= e($row['status']) ?></td></tr><?php endforeach; ?>
</tbody></table></section>
<?php renderFooter(); ?>
