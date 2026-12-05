<?php
session_start();
if (empty($_SESSION['payroll_admin'])) { header('Location: /', true, 303); exit; }
require_once __DIR__ . '/db_connect.php';
$h = static fn($v) => htmlspecialchars((string)$v, ENT_QUOTES, 'UTF-8');
$q = trim((string)($_GET['q'] ?? ''));
if (strlen($q) > 80) { http_response_code(400); $q = substr($q, 0, 80); }
$labels = [1 => 'Time-in AM', 2 => 'Time-out AM', 3 => 'Time-in PM', 4 => 'Time-out PM'];
$sql = 'SELECT a.id, a.work_date, a.datetime_log, a.log_type, e.name AS employee, d.name AS department
        FROM attendance a
        JOIN employee e ON e.id = a.employee_id
        LEFT JOIN department d ON d.id = e.department_id';
if ($q !== '') {
    $stmt = $conn->prepare($sql . ' WHERE e.name LIKE ? ORDER BY a.datetime_log DESC LIMIT 100');
    $pattern = '%' . $q . '%';
    $stmt->bind_param('s', $pattern);
    $stmt->execute();
    $rows = $stmt->get_result()->fetch_all(MYSQLI_ASSOC);
} else {
    $rows = $conn->query($sql . ' ORDER BY a.datetime_log DESC LIMIT 100')->fetch_all(MYSQLI_ASSOC);
}
?>
<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Attendance | Payroll</title><link rel="stylesheet" href="/assets/payroll.css"></head>
<body><main class="dashboard">
<header class="panel-nav"><strong>Payroll Management System</strong><nav class="menu" aria-label="Payroll navigation">
<a href="/dashboard.php">Overview</a><a class="current" href="/attendance.php">Attendance</a><a href="/payroll.php">Payroll List</a><a href="/employees.php">Employee List</a><a href="/department.php">Department List</a><a href="/position.php">Position List</a><a href="#">Allowance List</a><a href="#">Deduction List</a><a href="#">Users</a><a href="/logout.php">Sign out</a>
</nav></header>
<section class="panel wide"><p class="kicker">TIME & ATTENDANCE</p><h1>Attendance records</h1><p class="muted">Review employee time entries recorded during the November 2022 payroll period.</p>
<form action="/attendance.php" method="get" class="search-form"><label for="q">Employee</label><input id="q" name="q" maxlength="80" value="<?= $h($q) ?>" placeholder="Search employee"><button type="submit">Search</button><?php if ($q !== ''): ?><a class="button secondary" href="/attendance.php">Clear</a><?php endif; ?></form>
<table class="records"><thead><tr><th>Date</th><th>Employee</th><th>Department</th><th>Time record</th><th>Time</th></tr></thead><tbody>
<?php foreach ($rows as $row): ?><tr><td><?= $h(date('M d, Y', strtotime($row['work_date']))) ?></td><td><?= $h($row['employee']) ?></td><td><?= $h($row['department'] ?? 'Unassigned') ?></td><td><?= $h($labels[(int)$row['log_type']] ?? 'Time record') ?></td><td><?= $h(date('h:i A', strtotime($row['datetime_log']))) ?></td></tr><?php endforeach; ?>
<?php if (!$rows): ?><tr><td colspan="5">No attendance records found.</td></tr><?php endif; ?>
</tbody></table><p class="muted">Showing up to 100 time entries.</p></section></main></body></html>
