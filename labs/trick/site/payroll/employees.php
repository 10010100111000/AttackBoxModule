<?php
session_start();
if (empty($_SESSION['payroll_admin'])) {
    header('Location: /');
    exit;
}
require_once __DIR__ . '/db_connect.php';
$search = trim((string)($_GET['q'] ?? ''));
if (strlen($search) > 80) {
    http_response_code(400);
    exit('Search term is too long.');
}
$sql = 'SELECT e.id, e.name, d.name AS department
        FROM employee e LEFT JOIN department d ON d.id=e.department_id';
if ($search !== '') {
    $statement = $conn->prepare($sql . ' WHERE e.name LIKE ? ORDER BY e.name LIMIT 50');
    $pattern = '%' . $search . '%';
    $statement->bind_param('s', $pattern);
    $statement->execute();
    $result = $statement->get_result();
} else {
    $result = $conn->query($sql . ' ORDER BY e.name LIMIT 50');
}
$employees = $result instanceof mysqli_result ? $result->fetch_all(MYSQLI_ASSOC) : [];
$escape = static fn($x) => htmlspecialchars((string)$x, ENT_QUOTES, 'UTF-8');
?>
<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Employees | Payroll</title><link rel="stylesheet" href="/assets/payroll.css"></head>
<body><main class="dashboard">
<header class="panel-nav"><strong>Payroll Management System</strong><nav class="menu" aria-label="Payroll navigation"><a href="/dashboard.php">Overview</a><a class="current" href="/employees.php">Employees</a><a href="/payroll.php">Payroll records</a><a href="#" aria-disabled="true" title="Account settings are not available">Settings</a><a href="/logout.php">Sign out</a></nav></header>
<section class="panel wide"><p class="kicker">HUMAN RESOURCES</p><h1>Employee directory</h1><p class="muted">Search the current internal employee records.</p>
<form action="/employees.php" method="get" class="search-form"><label for="q">Employee name</label><input id="q" name="q" maxlength="80" value="<?= $escape($search) ?>" placeholder="Search by name"><button type="submit">Search</button></form>
<table class="records"><thead><tr><th>ID</th><th>Employee</th><th>Department</th></tr></thead><tbody>
<?php foreach ($employees as $person): ?>
<tr><td><?= (int)$person['id'] ?></td><td><?= $escape($person['name']) ?></td><td><?= $escape($person['department'] ?? 'Unassigned') ?></td></tr>
<?php endforeach; ?>
<?php if (!$employees): ?><tr><td colspan="3">No employees match this search.</td></tr><?php endif; ?>
</tbody></table></section></main></body></html>
