<?php
require_once __DIR__ . '/../includes/auth.php';
require_once __DIR__ . '/../includes/layout.php';
require_once __DIR__ . '/../config/db.php';
requireRole(['admin']);
$users = (int) $pdo->query('SELECT COUNT(*) FROM users')->fetchColumn();
$pending = (int) $pdo->query("SELECT COUNT(*) FROM notices WHERE status='pending'")->fetchColumn();
renderHeader('Administration');
?>
<div class="page-heading"><p class="eyebrow">UNIVERSITY OPERATIONS</p><h1>Administration</h1><p>Manage accounts, notices and academic reports.</p></div>
<div class="cards">
<section class="panel"><h2>Accounts</h2><p class="metric"><?= e($users) ?></p><a href="/admin/users.php">Manage users</a><p><a href="/admin/createuser.php">Create an account</a></p></section>
<section class="panel"><h2>Notice approvals</h2><p class="metric"><?= e($pending) ?></p><a href="/admin/notices.php">Review pending notices</a></section>
<section class="panel"><h2>Reports</h2><p>Academic, enrollment, financial and system reports.</p><a href="/admin/reports.php">Open reports</a></section>
</div>
<?php renderFooter(); ?>
