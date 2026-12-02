<?php
session_start();
if (empty($_SESSION['payroll_admin'])) {
    header('Location: /');
    exit;
}
require_once __DIR__ . '/db_connect.php';
$period = '2022-11';
$statement = $conn->prepare(
    'SELECT e.name AS employee, d.name AS department, p.period, p.status,
            COALESCE(SUM(pi.amount),0) AS total
     FROM payroll p
     JOIN employee e ON e.id=p.employee_id
     LEFT JOIN department d ON d.id=e.department_id
     LEFT JOIN payroll_items pi ON pi.payroll_id=p.id
     WHERE p.period = ?
     GROUP BY p.id, e.name, d.name, p.period, p.status
     ORDER BY e.name'
);
$statement->bind_param('s', $period);
$statement->execute();
$result = $statement->get_result();
$rows = $result instanceof mysqli_result ? $result->fetch_all(MYSQLI_ASSOC) : [];
$total = array_sum(array_map(static fn($row) => (float)$row['total'], $rows));
$escape = static fn($x) => htmlspecialchars((string)$x, ENT_QUOTES, 'UTF-8');
?>
<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Payroll records</title><link rel="stylesheet" href="/assets/payroll.css"></head>
<body><main class="dashboard">
<header class="panel-nav"><strong>Payroll Management System</strong><nav class="menu" aria-label="Payroll navigation"><a href="/dashboard.php">Overview</a><a href="/employees.php">Employees</a><a class="current" href="/payroll.php">Payroll records</a><a href="#" aria-disabled="true" title="Account settings are not available">Settings</a><a href="/logout.php">Sign out</a></nav></header>
<section class="panel wide"><p class="kicker">PAYROLL RECORDS</p><h1>November 2022 payroll</h1><p class="muted">Read-only period data from the payroll database. Review items before processing.</p>
<table class="records"><thead><tr><th>Employee</th><th>Department</th><th>Period</th><th>Status</th><th>Amount</th></tr></thead><tbody>
<?php foreach ($rows as $row): ?>
<tr><td><?= $escape($row['employee']) ?></td><td><?= $escape($row['department'] ?? 'Unassigned') ?></td><td><?= $escape($row['period']) ?></td><td><?= $escape(ucfirst($row['status'])) ?></td><td>$<?= number_format((float)$row['total'], 2) ?></td></tr>
<?php endforeach; ?>
<?php if (!$rows): ?><tr><td colspan="5">No payroll entries found.</td></tr><?php endif; ?>
</tbody></table><p class="record-total">Period total: <strong>$<?= number_format($total, 2) ?></strong></p></section>
</main></body></html>
