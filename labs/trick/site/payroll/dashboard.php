<?php
session_start();
if (empty($_SESSION['payroll_admin'])) {
    header('Location: /', true, 303);
    exit;
}
require_once __DIR__ . '/db_connect.php';
$summaryResult = $conn->query(
    "SELECT (SELECT COUNT(*) FROM employee) AS employees,
            (SELECT COUNT(*) FROM payroll WHERE status = 'pending') AS pending,
            (SELECT COUNT(*) FROM payroll WHERE status = 'approved') AS approved,
            (SELECT COALESCE(SUM(amount),0) FROM payroll_items) AS total"
);
$summary = $summaryResult instanceof mysqli_result
    ? $summaryResult->fetch_assoc()
    : ['employees' => 0, 'pending' => 0, 'approved' => 0, 'total' => 0];
?>
<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Payroll Overview</title><link rel="stylesheet" href="/assets/payroll.css"></head>
<body><main class="dashboard">
<header class="panel-nav"><strong>Payroll Management System</strong><nav class="menu" aria-label="Payroll navigation"><a class="current" href="/dashboard.php">Overview</a><a href="/attendance.php">Attendance</a><a href="/payroll.php">Payroll List</a><a href="/employees.php">Employee List</a><a href="/department.php">Department List</a><a href="/position.php">Position List</a><a href="#">Allowance List</a><a href="#">Deduction List</a><a href="#">Users</a><a href="/logout.php">Sign out</a></nav></header>
<section class="panel wide"><p class="kicker">ADMINISTRATION</p><h1>Payroll overview</h1><p class="muted">Manage employee records and payroll entries for your organization.</p>
<div class="stats"><article><span>Employees</span><strong><?= (int)$summary['employees'] ?></strong></article><article><span>Pending reviews</span><strong><?= (int)$summary['pending'] ?></strong></article><article><span>Approved records</span><strong><?= (int)$summary['approved'] ?></strong></article><article><span>Payroll total</span><strong>$<?= number_format((float)$summary['total'], 2) ?></strong></article></div>
</section>
<section class="panel wide dashboard-actions"><h2>Administration</h2><p>Maintain the employee directory and create, review or update monthly payroll records.</p><div class="action-links"><a class="button" href="/employees.php">Manage employees</a><a class="button" href="/payroll.php">Manage payroll</a></div></section>
</main></body></html>
