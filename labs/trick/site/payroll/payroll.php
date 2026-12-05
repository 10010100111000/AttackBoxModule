<?php
session_start();
if (empty($_SESSION['payroll_admin'])) {
    header('Location: /', true, 303);
    exit;
}
require_once __DIR__ . '/db_connect.php';
$escape = static fn($value) => htmlspecialchars((string)$value, ENT_QUOTES, 'UTF-8');
$error = '';
$notice = isset($_GET['notice']) ? 'Payroll record saved.' : '';
$editId = (int)($_GET['edit'] ?? 0);
$form = ['id' => 0, 'employee_id' => 0, 'period' => '2022-11', 'status' => 'pending', 'amount' => ''];

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $action = (string)($_POST['action'] ?? '');
    if ($action === 'save') {
        $id = (int)($_POST['id'] ?? 0);
        $employeeId = (int)($_POST['employee_id'] ?? 0);
        $period = trim((string)($_POST['period'] ?? ''));
        $status = (string)($_POST['status'] ?? '');
        $amountRaw = trim((string)($_POST['amount'] ?? ''));
        $form = ['id' => $id, 'employee_id' => $employeeId, 'period' => $period, 'status' => $status, 'amount' => $amountRaw];
        if (!preg_match('/^\d{4}-(0[1-9]|1[0-2])$/', $period)) {
            $error = 'Choose a valid payroll month.';
        } elseif (!in_array($status, ['pending', 'approved'], true)) {
            $error = 'Choose a valid payroll status.';
        } elseif (!is_numeric($amountRaw) || (float)$amountRaw < 0 || (float)$amountRaw > 100000000) {
            $error = 'Enter a valid payroll amount.';
        } else {
            $employeeCheck = $conn->prepare('SELECT id FROM employee WHERE id = ?');
            $employeeCheck->bind_param('i', $employeeId);
            $employeeCheck->execute();
            if (!$employeeCheck->get_result()->fetch_assoc()) {
                $error = 'Select an existing employee.';
            } else {
                $duplicate = $conn->prepare('SELECT id FROM payroll WHERE employee_id = ? AND period = ? AND id <> ? LIMIT 1');
                $duplicate->bind_param('isi', $employeeId, $period, $id);
                $duplicate->execute();
                if ($duplicate->get_result()->fetch_assoc()) {
                    $error = 'A payroll record already exists for this employee and month.';
                } else {
                    $amount = (float)$amountRaw;
                    $conn->begin_transaction();
                    try {
                        if ($id > 0) {
                            $statement = $conn->prepare('UPDATE payroll SET employee_id = ?, period = ?, status = ? WHERE id = ?');
                            $statement->bind_param('issi', $employeeId, $period, $status, $id);
                            $statement->execute();
                            $check = $conn->prepare('SELECT id FROM payroll WHERE id = ?');
                            $check->bind_param('i', $id);
                            $check->execute();
                            if (!$check->get_result()->fetch_assoc()) {
                                throw new RuntimeException('Payroll record not found.');
                            }
                            $removeItems = $conn->prepare('DELETE FROM payroll_items WHERE payroll_id = ?');
                            $removeItems->bind_param('i', $id);
                            $removeItems->execute();
                            $payrollId = $id;
                        } else {
                            $statement = $conn->prepare('INSERT INTO payroll (employee_id, period, status) VALUES (?, ?, ?)');
                            $statement->bind_param('iss', $employeeId, $period, $status);
                            $statement->execute();
                            $payrollId = (int)$conn->insert_id;
                        }
                        $item = $conn->prepare('INSERT INTO payroll_items (payroll_id, amount) VALUES (?, ?)');
                        $item->bind_param('id', $payrollId, $amount);
                        $item->execute();
                        $conn->commit();
                        header('Location: /payroll.php?period=' . urlencode($period) . '&notice=saved', true, 303);
                        exit;
                    } catch (Throwable $exception) {
                        $conn->rollback();
                        $error = $exception instanceof RuntimeException ? $exception->getMessage() : 'The payroll record could not be saved.';
                    }
                }
            }
        }
        $editId = $id;
    } elseif ($action === 'delete') {
        $id = (int)($_POST['id'] ?? 0);
        $periodLookup = $conn->prepare('SELECT period FROM payroll WHERE id = ?');
        $periodLookup->bind_param('i', $id);
        $periodLookup->execute();
        $periodRecord = $periodLookup->get_result()->fetch_assoc();
        if (!$periodRecord) {
            $error = 'Payroll record not found.';
        } else {
            $conn->begin_transaction();
            try {
                $removeItems = $conn->prepare('DELETE FROM payroll_items WHERE payroll_id = ?');
                $removeItems->bind_param('i', $id);
                $removeItems->execute();
                $removePayroll = $conn->prepare('DELETE FROM payroll WHERE id = ?');
                $removePayroll->bind_param('i', $id);
                $removePayroll->execute();
                if ($removePayroll->affected_rows !== 1) {
                    throw new RuntimeException('Payroll record not found.');
                }
                $conn->commit();
                header('Location: /payroll.php?period=' . urlencode($periodRecord['period']) . '&notice=deleted', true, 303);
                exit;
            } catch (Throwable $exception) {
                $conn->rollback();
                $error = $exception instanceof RuntimeException ? $exception->getMessage() : 'The payroll record could not be deleted.';
            }
        }
    } else {
        http_response_code(400);
        $error = 'Unknown payroll action.';
    }
}

if ($editId > 0 && $_SERVER['REQUEST_METHOD'] !== 'POST') {
    $statement = $conn->prepare(
        'SELECT p.id, p.employee_id, p.period, p.status, COALESCE(SUM(pi.amount),0) AS amount
         FROM payroll p LEFT JOIN payroll_items pi ON pi.payroll_id = p.id
         WHERE p.id = ? GROUP BY p.id, p.employee_id, p.period, p.status'
    );
    $statement->bind_param('i', $editId);
    $statement->execute();
    $record = $statement->get_result()->fetch_assoc();
    if ($record) {
        $form = $record;
    } else {
        http_response_code(404);
        $error = 'Payroll record not found.';
        $editId = 0;
    }
}

$employees = $conn->query('SELECT id, name FROM employee ORDER BY name')->fetch_all(MYSQLI_ASSOC);
$period = trim((string)($_GET['period'] ?? ''));
$periods = $conn->query('SELECT DISTINCT period FROM payroll ORDER BY period DESC')->fetch_all(MYSQLI_ASSOC);
if ($period !== '' && !preg_match('/^\d{4}-(0[1-9]|1[0-2])$/', $period)) {
    http_response_code(400);
    $error = 'Choose a valid payroll month.';
    $period = '';
}
$sql = 'SELECT p.id, e.name AS employee, d.name AS department, p.period, p.status,
               COALESCE(SUM(pi.amount),0) AS total
        FROM payroll p
        JOIN employee e ON e.id=p.employee_id
        LEFT JOIN department d ON d.id=e.department_id
        LEFT JOIN payroll_items pi ON pi.payroll_id=p.id';
if ($period !== '') {
    $statement = $conn->prepare($sql . ' WHERE p.period = ? GROUP BY p.id, e.name, d.name, p.period, p.status ORDER BY e.name');
    $statement->bind_param('s', $period);
    $statement->execute();
    $rows = $statement->get_result()->fetch_all(MYSQLI_ASSOC);
} else {
    $rows = $conn->query($sql . ' GROUP BY p.id, e.name, d.name, p.period, p.status ORDER BY p.period DESC, e.name')->fetch_all(MYSQLI_ASSOC);
}
$total = array_sum(array_map(static fn($row) => (float)$row['total'], $rows));
?>
<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Payroll records</title><link rel="stylesheet" href="/assets/payroll.css"></head>
<body><main class="dashboard">
<header class="panel-nav"><strong>Payroll Management System</strong><nav class="menu" aria-label="Payroll navigation"><a href="/dashboard.php">Overview</a><a href="/employees.php">Employees</a><a class="current" href="/payroll.php">Payroll records</a><a href="/logout.php">Sign out</a></nav></header>
<?php if ($error !== ''): ?><p class="notice error" role="alert"><?= $escape($error) ?></p><?php elseif ($notice !== ''): ?><p class="notice" role="status"><?= $escape($notice) ?></p><?php endif; ?>
<section class="panel wide"><p class="kicker">PAYROLL ADMINISTRATION</p><h1><?= $form['id'] ? 'Edit payroll record' : 'Payroll records' ?></h1><p class="muted">Create and maintain employee payroll entries, amounts and approval status.</p>
<form action="/payroll.php" method="post" class="record-form">
<input type="hidden" name="action" value="save"><input type="hidden" name="id" value="<?= (int)$form['id'] ?>">
<div class="field"><label for="employee_id">Employee</label><select id="employee_id" name="employee_id" required><option value="">Select employee</option><?php foreach ($employees as $employee): ?><option value="<?= (int)$employee['id'] ?>" <?= (int)$form['employee_id'] === (int)$employee['id'] ? 'selected' : '' ?>><?= $escape($employee['name']) ?></option><?php endforeach; ?></select></div>
<div class="field"><label for="period">Payroll month</label><input id="period" name="period" type="month" required value="<?= $escape($form['period']) ?>"></div>
<div class="field"><label for="amount">Net pay amount</label><input id="amount" name="amount" type="number" min="0" max="100000000" step="0.01" required value="<?= $escape($form['amount']) ?>"></div>
<div class="field"><label for="status">Status</label><select id="status" name="status"><option value="pending" <?= $form['status'] === 'pending' ? 'selected' : '' ?>>Pending</option><option value="approved" <?= $form['status'] === 'approved' ? 'selected' : '' ?>>Approved</option></select></div>
<div class="form-actions"><button type="submit"><?= $form['id'] ? 'Save changes' : 'Create payroll record' ?></button><?php if ($form['id']): ?><a class="button secondary" href="/payroll.php">Cancel</a><?php endif; ?></div>
</form></section>
<section class="panel wide"><div class="section-heading"><div><h2>Payroll ledger</h2><p class="muted">Filter by month, then edit or remove a payroll entry.</p></div><form action="/payroll.php" method="get" class="search-form"><label for="filter-period">Period</label><select id="filter-period" name="period"><option value="">All periods</option><?php foreach ($periods as $option): ?><option value="<?= $escape($option['period']) ?>" <?= $period === $option['period'] ? 'selected' : '' ?>><?= $escape($option['period']) ?></option><?php endforeach; ?></select><button type="submit">Filter</button></form></div>
<table class="records"><thead><tr><th>Employee</th><th>Department</th><th>Period</th><th>Status</th><th>Amount</th><th>Actions</th></tr></thead><tbody>
<?php foreach ($rows as $row): ?><tr><td><?= $escape($row['employee']) ?></td><td><?= $escape($row['department'] ?? 'Unassigned') ?></td><td><?= $escape($row['period']) ?></td><td><span class="status-pill <?= $escape($row['status']) ?>"><?= $escape(ucfirst($row['status'])) ?></span></td><td>$<?= number_format((float)$row['total'], 2) ?></td><td class="row-actions"><a class="button small secondary" href="/payroll.php?edit=<?= (int)$row['id'] ?>">Edit</a><form method="post" action="/payroll.php" class="inline-form" onsubmit="return confirm('Delete this payroll record?')"><input type="hidden" name="action" value="delete"><input type="hidden" name="id" value="<?= (int)$row['id'] ?>"><button class="small danger" type="submit">Delete</button></form></td></tr><?php endforeach; ?>
<?php if (!$rows): ?><tr><td colspan="6">No payroll entries found for this period.</td></tr><?php endif; ?>
</tbody></table><p class="record-total">Period total: <strong>$<?= number_format($total, 2) ?></strong></p></section>
</main></body></html>
