<?php
session_start();
if (empty($_SESSION['payroll_admin'])) { header('Location: /', true, 303); exit; }
require_once __DIR__ . '/db_connect.php';
$rows = $conn->query(
    'SELECT p.id, p.name, d.name AS department
     FROM position p LEFT JOIN department d ON d.id = p.department_id
     ORDER BY d.name, p.name'
)->fetch_all(MYSQLI_ASSOC);
$h = static fn($v) => htmlspecialchars((string)$v, ENT_QUOTES, 'UTF-8');
?>
<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Positions | Payroll</title><link rel="stylesheet" href="/assets/payroll.css"></head>
<body><main class="dashboard">
<header class="panel-nav"><strong>Payroll Management System</strong><nav class="menu" aria-label="Payroll navigation">
<a href="/dashboard.php">Overview</a><a href="/attendance.php">Attendance</a><a href="/payroll.php">Payroll List</a><a href="/employees.php">Employee List</a><a href="/department.php">Department List</a><a class="current" href="/position.php">Position List</a><a href="#">Allowance List</a><a href="#">Deduction List</a><a href="#">Users</a><a href="/logout.php">Sign out</a>
</nav></header>
<section class="panel wide"><p class="kicker">ORGANIZATION</p><h1>Position directory</h1><p class="muted">Review the job positions associated with each department.</p>
<table class="records"><thead><tr><th>#</th><th>Position</th><th>Department</th></tr></thead><tbody>
<?php foreach ($rows as $row): ?><tr><td><?= (int)$row['id'] ?></td><td><?= $h($row['name']) ?></td><td><?= $h($row['department'] ?? 'Unassigned') ?></td></tr><?php endforeach; ?>
<?php if (!$rows): ?><tr><td colspan="3">No positions have been configured.</td></tr><?php endif; ?>
</tbody></table></section></main></body></html>
