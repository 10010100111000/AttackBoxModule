<?php
session_start();
if (empty($_SESSION['payroll_admin'])) {
    header('Location: /', true, 303);
    exit;
}
require_once __DIR__ . '/db_connect.php';
$escape = static fn($value) => htmlspecialchars((string)$value, ENT_QUOTES, 'UTF-8');
$error = '';
$notice = isset($_GET['notice']) ? 'Employee record saved.' : '';
$search = trim((string)($_GET['q'] ?? ''));
$editId = (int)($_GET['edit'] ?? 0);
$form = ['id' => 0, 'name' => '', 'department_id' => 1, 'salary' => ''];

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $action = (string)($_POST['action'] ?? '');
    if ($action === 'save') {
        $id = (int)($_POST['id'] ?? 0);
        $name = trim((string)($_POST['name'] ?? ''));
        $departmentId = (int)($_POST['department_id'] ?? 0);
        $salaryRaw = trim((string)($_POST['salary'] ?? ''));
        $form = ['id' => $id, 'name' => $name, 'department_id' => $departmentId, 'salary' => $salaryRaw];
        if ($name === '' || strlen($name) > 120) {
            $error = 'Enter an employee name between 1 and 120 characters.';
        } elseif (!is_numeric($salaryRaw) || (float)$salaryRaw < 0 || (float)$salaryRaw > 10000000) {
            $error = 'Enter a valid monthly salary.';
        } else {
            $departmentCheck = $conn->prepare('SELECT id FROM department WHERE id = ?');
            $departmentCheck->bind_param('i', $departmentId);
            $departmentCheck->execute();
            if (!$departmentCheck->get_result()->fetch_assoc()) {
                $error = 'Select an existing department.';
            } else {
                $salary = (float)$salaryRaw;
                if ($id > 0) {
                    $statement = $conn->prepare('UPDATE employee SET name = ?, department_id = ?, salary = ? WHERE id = ?');
                    $statement->bind_param('sidi', $name, $departmentId, $salary, $id);
                } else {
                    $statement = $conn->prepare('INSERT INTO employee (name, department_id, salary) VALUES (?, ?, ?)');
                    $statement->bind_param('sid', $name, $departmentId, $salary);
                }
                if ($statement->execute()) {
                    header('Location: /employees.php?notice=saved', true, 303);
                    exit;
                }
                $error = 'The employee record could not be saved. Please try again.';
            }
        }
        $editId = $id;
    } elseif ($action === 'delete') {
        $id = (int)($_POST['id'] ?? 0);
        $linked = $conn->prepare('SELECT COUNT(*) AS total FROM payroll WHERE employee_id = ?');
        $linked->bind_param('i', $id);
        $linked->execute();
        $count = (int)$linked->get_result()->fetch_assoc()['total'];
        if ($id < 1) {
            $error = 'Select a valid employee.';
        } elseif ($count > 0) {
            $error = 'This employee has payroll history and cannot be deleted. Remove or reassign the payroll records first.';
        } else {
            $delete = $conn->prepare('DELETE FROM employee WHERE id = ?');
            $delete->bind_param('i', $id);
            if ($delete->execute() && $delete->affected_rows === 1) {
                header('Location: /employees.php?notice=deleted', true, 303);
                exit;
            }
            $error = 'The employee record was not found.';
        }
    } else {
        http_response_code(400);
        $error = 'Unknown employee action.';
    }
}

if ($editId > 0 && $_SERVER['REQUEST_METHOD'] !== 'POST') {
    $statement = $conn->prepare('SELECT id, name, department_id, salary FROM employee WHERE id = ?');
    $statement->bind_param('i', $editId);
    $statement->execute();
    $record = $statement->get_result()->fetch_assoc();
    if ($record) {
        $form = $record;
    } else {
        http_response_code(404);
        $error = 'Employee record not found.';
        $editId = 0;
    }
}

$departments = $conn->query('SELECT id, name FROM department ORDER BY name')->fetch_all(MYSQLI_ASSOC);
if (strlen($search) > 80) {
    http_response_code(400);
    $error = 'Search term is too long.';
    $search = substr($search, 0, 80);
}
if ($search !== '') {
    $statement = $conn->prepare(
        'SELECT e.id, e.name, e.salary, d.name AS department
         FROM employee e LEFT JOIN department d ON d.id = e.department_id
         WHERE e.name LIKE ? ORDER BY e.name LIMIT 50'
    );
    $pattern = '%' . $search . '%';
    $statement->bind_param('s', $pattern);
    $statement->execute();
    $employees = $statement->get_result()->fetch_all(MYSQLI_ASSOC);
} else {
    $employees = $conn->query(
        'SELECT e.id, e.name, e.salary, d.name AS department
         FROM employee e LEFT JOIN department d ON d.id = e.department_id
         ORDER BY e.name LIMIT 50'
    )->fetch_all(MYSQLI_ASSOC);
}
?>
<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Employees | Payroll</title><link rel="stylesheet" href="/assets/payroll.css"></head>
<body><main class="dashboard">
<header class="panel-nav"><strong>Payroll Management System</strong><nav class="menu" aria-label="Payroll navigation"><a href="/dashboard.php">Overview</a><a class="current" href="/employees.php">Employees</a><a href="/payroll.php">Payroll records</a><a href="/logout.php">Sign out</a></nav></header>
<?php if ($error !== ''): ?><p class="notice error" role="alert"><?= $escape($error) ?></p><?php elseif ($notice !== ''): ?><p class="notice" role="status"><?= $escape($notice) ?></p><?php endif; ?>
<section class="panel wide"><p class="kicker">HUMAN RESOURCES</p><h1><?= $form['id'] ? 'Edit employee' : 'Employee directory' ?></h1><p class="muted">Manage employee records, departments and monthly salary details.</p>
<form action="/employees.php" method="post" class="record-form">
<input type="hidden" name="action" value="save"><input type="hidden" name="id" value="<?= (int)$form['id'] ?>">
<div class="field"><label for="name">Employee name</label><input id="name" name="name" maxlength="120" required value="<?= $escape($form['name']) ?>"></div>
<div class="field"><label for="department_id">Department</label><select id="department_id" name="department_id" required><?php foreach ($departments as $department): ?><option value="<?= (int)$department['id'] ?>" <?= (int)$form['department_id'] === (int)$department['id'] ? 'selected' : '' ?>><?= $escape($department['name']) ?></option><?php endforeach; ?></select></div>
<div class="field"><label for="salary">Monthly salary</label><input id="salary" name="salary" type="number" min="0" max="10000000" step="0.01" required value="<?= $escape($form['salary']) ?>"></div>
<div class="form-actions"><button type="submit"><?= $form['id'] ? 'Save changes' : 'Add employee' ?></button><?php if ($form['id']): ?><a class="button secondary" href="/employees.php">Cancel</a><?php endif; ?></div>
</form></section>
<section class="panel wide"><div class="section-heading"><div><h2>Employee records</h2><p class="muted">Search and manage the current employee directory.</p></div><form action="/employees.php" method="get" class="search-form"><label for="q">Search name</label><input id="q" name="q" maxlength="80" value="<?= $escape($search) ?>" placeholder="Search employees"><button type="submit">Search</button><?php if ($search !== ''): ?><a class="button secondary" href="/employees.php">Clear</a><?php endif; ?></form></div>
<table class="records"><thead><tr><th>ID</th><th>Employee</th><th>Department</th><th>Monthly salary</th><th>Actions</th></tr></thead><tbody>
<?php foreach ($employees as $person): ?><tr><td><?= (int)$person['id'] ?></td><td><?= $escape($person['name']) ?></td><td><?= $escape($person['department'] ?? 'Unassigned') ?></td><td>$<?= number_format((float)$person['salary'], 2) ?></td><td class="row-actions"><a class="button small secondary" href="/employees.php?edit=<?= (int)$person['id'] ?>">Edit</a><form method="post" action="/employees.php" class="inline-form" onsubmit="return confirm('Delete this employee record?')"><input type="hidden" name="action" value="delete"><input type="hidden" name="id" value="<?= (int)$person['id'] ?>"><button class="small danger" type="submit">Delete</button></form></td></tr><?php endforeach; ?>
<?php if (!$employees): ?><tr><td colspan="5">No employees match this search.</td></tr><?php endif; ?>
</tbody></table></section></main></body></html>
