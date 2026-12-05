<?php
session_start();
if (empty($_SESSION['payroll_admin'])) { header('Location: /', true, 303); exit; }
require_once __DIR__ . '/db_connect.php';
$h = static fn($v) => htmlspecialchars((string)$v, ENT_QUOTES, 'UTF-8');
$error = '';
$notice = isset($_GET['notice']) ? 'Employee record saved.' : '';
$q = trim((string)($_GET['q'] ?? ''));
$form = ['id'=>0, 'name'=>'', 'department_id'=>1, 'salary'=>''];
$edit = (int)($_GET['edit'] ?? 0);

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $action = (string)($_POST['action'] ?? '');
    if ($action === 'save') {
        $id = (int)($_POST['id'] ?? 0);
        $name = trim((string)($_POST['name'] ?? ''));
        $department = (int)($_POST['department_id'] ?? 0);
        $salaryText = trim((string)($_POST['salary'] ?? ''));
        $form = ['id'=>$id, 'name'=>$name, 'department_id'=>$department, 'salary'=>$salaryText];
        if ($name === '' || strlen($name) > 120) $error = 'Enter an employee name between 1 and 120 characters.';
        elseif (!is_numeric($salaryText) || (float)$salaryText < 0 || (float)$salaryText > 10000000) $error = 'Enter a valid monthly salary.';
        else {
            $check = $conn->prepare('SELECT id FROM department WHERE id=?');
            $check->bind_param('i', $department); $check->execute();
            if (!$check->get_result()->fetch_assoc()) $error = 'Select an existing department.';
            else {
                $salary = (float)$salaryText;
                if ($id > 0) {
                    $stmt = $conn->prepare('UPDATE employee SET name=?, department_id=?, salary=? WHERE id=?');
                    $stmt->bind_param('sidi', $name, $department, $salary, $id);
                } else {
                    $stmt = $conn->prepare('INSERT INTO employee (name, department_id, salary) VALUES (?, ?, ?)');
                    $stmt->bind_param('sid', $name, $department, $salary);
                }
                if ($stmt->execute()) { header('Location: /employees.php?notice=saved', true, 303); exit; }
                $error = 'The employee record could not be saved.';
            }
        }
        $edit = $id;
    } elseif ($action === 'delete') {
        $id = (int)($_POST['id'] ?? 0);
        $check = $conn->prepare('SELECT COUNT(*) AS n FROM payroll WHERE employee_id=?');
        $check->bind_param('i', $id); $check->execute();
        if ($id < 1) $error = 'Select a valid employee.';
        elseif ((int)$check->get_result()->fetch_assoc()['n'] > 0) $error = 'This employee has payroll history and cannot be deleted. Remove the related payroll records first.';
        else {
            $stmt = $conn->prepare('DELETE FROM employee WHERE id=?');
            $stmt->bind_param('i', $id);
            if ($stmt->execute() && $stmt->affected_rows === 1) { header('Location: /employees.php?notice=deleted', true, 303); exit; }
            $error = 'Employee record not found.';
        }
    } else { http_response_code(400); $error = 'Unknown employee action.'; }
}
if ($edit > 0 && $_SERVER['REQUEST_METHOD'] !== 'POST') {
    $stmt = $conn->prepare('SELECT id,name,department_id,salary FROM employee WHERE id=?');
    $stmt->bind_param('i', $edit); $stmt->execute();
    $record = $stmt->get_result()->fetch_assoc();
    if ($record) $form = $record;
    else { http_response_code(404); $error = 'Employee record not found.'; }
}
$departments = $conn->query('SELECT id,name FROM department ORDER BY name')->fetch_all(MYSQLI_ASSOC);
if (strlen($q) > 80) { http_response_code(400); $error = 'Search term is too long.'; $q = substr($q, 0, 80); }
if ($q !== '') {
    $stmt = $conn->prepare('SELECT e.id,e.name,e.salary,d.name AS department FROM employee e LEFT JOIN department d ON d.id=e.department_id WHERE e.name LIKE ? ORDER BY e.name LIMIT 50');
    $pattern = '%' . $q . '%'; $stmt->bind_param('s', $pattern); $stmt->execute();
    $rows = $stmt->get_result()->fetch_all(MYSQLI_ASSOC);
} else {
    $rows = $conn->query('SELECT e.id,e.name,e.salary,d.name AS department FROM employee e LEFT JOIN department d ON d.id=e.department_id ORDER BY e.name LIMIT 50')->fetch_all(MYSQLI_ASSOC);
}
?>
<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Employees | Payroll</title><link rel="stylesheet" href="/assets/payroll.css"></head>
<body><main class="dashboard">
<header class="panel-nav"><strong>Payroll Management System</strong><nav class="menu" aria-label="Payroll navigation"><a href="/dashboard.php">Overview</a><a href="/attendance.php">Attendance</a><a href="/payroll.php">Payroll List</a><a class="current" href="/employees.php">Employee List</a><a href="/department.php">Department List</a><a href="/position.php">Position List</a><a href="#">Allowance List</a><a href="#">Deduction List</a><a href="#">Users</a><a href="/logout.php">Sign out</a></nav></header>
<?php if ($error): ?><p class="notice error" role="alert"><?= $h($error) ?></p><?php elseif ($notice): ?><p class="notice" role="status"><?= $h($notice) ?></p><?php endif; ?>
<section class="panel wide"><p class="kicker">HUMAN RESOURCES</p><h1><?= $form['id'] ? 'Edit employee' : 'Employee directory' ?></h1><p class="muted">Create and maintain employee records, departments and monthly salary details.</p>
<form action="/employees.php" method="post" class="record-form">
<input type="hidden" name="action" value="save"><input type="hidden" name="id" value="<?= (int)$form['id'] ?>">
<div class="field"><label for="name">Employee name</label><input id="name" name="name" maxlength="120" required value="<?= $h($form['name']) ?>"></div>
<div class="field"><label for="department_id">Department</label><select id="department_id" name="department_id" required><?php foreach ($departments as $d): ?><option value="<?= (int)$d['id'] ?>" <?= (int)$form['department_id'] === (int)$d['id'] ? 'selected' : '' ?>><?= $h($d['name']) ?></option><?php endforeach; ?></select></div>
<div class="field"><label for="salary">Monthly salary</label><input id="salary" name="salary" type="number" min="0" max="10000000" step="0.01" required value="<?= $h($form['salary']) ?>"></div>
<div class="form-actions"><button type="submit"><?= $form['id'] ? 'Save changes' : 'Add employee' ?></button><?php if ($form['id']): ?><a class="button secondary" href="/employees.php">Cancel</a><?php endif; ?></div>
</form></section>
<section class="panel wide"><div class="section-heading"><div><h2>Employee records</h2><p class="muted">Search and manage the current employee directory.</p></div><form action="/employees.php" method="get" class="search-form"><label for="q">Search name</label><input id="q" name="q" maxlength="80" value="<?= $h($q) ?>" placeholder="Search employees"><button type="submit">Search</button><?php if ($q !== ''): ?><a class="button secondary" href="/employees.php">Clear</a><?php endif; ?></form></div>
<table class="records"><thead><tr><th>ID</th><th>Employee</th><th>Department</th><th>Monthly salary</th><th>Actions</th></tr></thead><tbody>
<?php foreach ($rows as $row): ?><tr><td><?= (int)$row['id'] ?></td><td><?= $h($row['name']) ?></td><td><?= $h($row['department'] ?? 'Unassigned') ?></td><td>$<?= number_format((float)$row['salary'],2) ?></td><td class="row-actions"><a class="button small secondary" href="/employees.php?edit=<?= (int)$row['id'] ?>">Edit</a><form method="post" action="/employees.php" class="inline-form" onsubmit="return confirm('Delete this employee record?')"><input type="hidden" name="action" value="delete"><input type="hidden" name="id" value="<?= (int)$row['id'] ?>"><button class="small danger" type="submit">Delete</button></form></td></tr><?php endforeach; ?>
<?php if (!$rows): ?><tr><td colspan="5">No employees match this search.</td></tr><?php endif; ?>
</tbody></table></section></main></body></html>
