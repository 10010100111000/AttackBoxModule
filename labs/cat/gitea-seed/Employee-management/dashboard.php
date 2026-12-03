<?php
$valid_username = 'admin';
$valid_password = 'IKw75eR0MR7CMIxhH0';

if (!isset($_SERVER['PHP_AUTH_USER']) || !isset($_SERVER['PHP_AUTH_PW']) ||
    $_SERVER['PHP_AUTH_USER'] !== $valid_username || $_SERVER['PHP_AUTH_PW'] !== $valid_password) {
    header('WWW-Authenticate: Basic realm="Employee Management"');
    header('HTTP/1.0 401 Unauthorized');
    exit;
}

$db = new PDO('sqlite:' . __DIR__ . '/employee.db');
$db->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);
$db->exec('CREATE TABLE IF NOT EXISTS employees (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    department TEXT NOT NULL,
    role TEXT NOT NULL
)');
$db->exec('CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT NOT NULL DEFAULT "",
    assignee_id INTEGER NOT NULL,
    status TEXT NOT NULL DEFAULT "Open",
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (assignee_id) REFERENCES employees(id)
)');

$employeeCount = (int)$db->query('SELECT COUNT(*) FROM employees')->fetchColumn();
if ($employeeCount === 0) {
    $seedEmployees = [
        ['Rosa Mendoza', 'Operations', 'Department Administrator'],
        ['Axel', 'Engineering', 'Employee'],
        ['Jobert Cervantes', 'Human Resources', 'Reviewer'],
        ['Fabian Carachure', 'Engineering', 'Employee']
    ];
    $insertEmployee = $db->prepare('INSERT INTO employees(name, department, role) VALUES(?, ?, ?)');
    foreach ($seedEmployees as $employee) {
        $insertEmployee->execute($employee);
    }

    $seedTasks = [
        ['Review new service proposals', 'Check submitted project repositories and descriptions.', 2, 'Open'],
        ['Prepare employee task assignments', 'Confirm the current department task list.', 1, 'In progress'],
        ['Review onboarding documentation', 'Check the employee management documentation.', 3, 'Done'],
        ['Update service inventory', 'Record the current internal services.', 4, 'Open']
    ];
    $insertTask = $db->prepare('INSERT INTO tasks(title, description, assignee_id, status) VALUES(?, ?, ?, ?)');
    foreach ($seedTasks as $task) {
        $insertTask->execute($task);
    }
}

$error = '';
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $action = $_POST['action'] ?? '';
    if ($action === 'create_task') {
        $title = trim($_POST['title'] ?? '');
        $description = trim($_POST['description'] ?? '');
        $assignee = filter_var($_POST['assignee_id'] ?? null, FILTER_VALIDATE_INT);
        if ($title === '' || !$assignee) {
            $error = 'A task title and employee are required.';
        } else {
            $insert = $db->prepare('INSERT INTO tasks(title, description, assignee_id) VALUES(:title, :description, :assignee)');
            $insert->execute([':title' => $title, ':description' => $description, ':assignee' => $assignee]);
            header('Location: dashboard.php');
            exit;
        }
    } elseif ($action === 'update_status') {
        $taskId = filter_var($_POST['task_id'] ?? null, FILTER_VALIDATE_INT);
        $status = $_POST['status'] ?? '';
        if ($taskId && in_array($status, ['Open', 'In progress', 'Done'], true)) {
            $update = $db->prepare('UPDATE tasks SET status = :status WHERE id = :id');
            $update->execute([':status' => $status, ':id' => $taskId]);
            header('Location: dashboard.php');
            exit;
        }
        $error = 'The requested task update is invalid.';
    }
}

$employees = $db->query('SELECT id, name, department, role FROM employees ORDER BY department, name')->fetchAll(PDO::FETCH_ASSOC);
$tasks = $db->query('SELECT tasks.id, tasks.title, tasks.description, tasks.status, tasks.created_at, employees.name AS assignee, employees.department
    FROM tasks JOIN employees ON employees.id = tasks.assignee_id
    ORDER BY tasks.created_at DESC, tasks.id DESC')->fetchAll(PDO::FETCH_ASSOC);
$counts = ['Open' => 0, 'In progress' => 0, 'Done' => 0];
foreach ($tasks as $task) {
    if (isset($counts[$task['status']])) {
        $counts[$task['status']]++;
    }
}
function h($value) {
    return htmlspecialchars((string)$value, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
}
?><!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Employee Management</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>
<header class="topbar">
    <div>
        <span class="eyebrow">INTERNAL WORKSPACE</span>
        <h1>Employee Management</h1>
    </div>
    <a class="logout" href="logout.php">Sign out</a>
</header>
<main class="layout">
    <section class="welcome">
        <div>
            <p class="eyebrow">OPERATIONS OVERVIEW</p>
            <h2>Team tasks and assignments</h2>
            <p>Review the current workload and keep department assignments up to date.</p>
        </div>
        <div class="summary">
            <div><strong><?= count($employees) ?></strong><span>Employees</span></div>
            <div><strong><?= count($tasks) ?></strong><span>Total tasks</span></div>
        </div>
    </section>

    <?php if ($error !== ''): ?>
        <p class="notice error"><?= h($error) ?></p>
    <?php endif; ?>

    <section class="columns">
        <article class="panel chart-panel">
            <div class="panel-heading"><div><p class="eyebrow">WORKLOAD</p><h2>Task status</h2></div></div>
            <canvas id="taskChart" height="180"></canvas>
        </article>
        <article class="panel">
            <div class="panel-heading"><div><p class="eyebrow">DIRECTORY</p><h2>Employees</h2></div></div>
            <div class="employee-list">
                <?php foreach ($employees as $employee): ?>
                    <div class="employee">
                        <span class="avatar"><?= h(strtoupper(substr($employee['name'], 0, 1))) ?></span>
                        <div><strong><?= h($employee['name']) ?></strong><small><?= h($employee['department']) ?> · <?= h($employee['role']) ?></small></div>
                    </div>
                <?php endforeach; ?>
            </div>
        </article>
    </section>

    <section class="panel">
        <div class="panel-heading"><div><p class="eyebrow">TASK REGISTER</p><h2>Assigned work</h2></div></div>
        <div class="table-wrap">
            <table>
                <thead><tr><th>Task</th><th>Assignee</th><th>Department</th><th>Status</th><th>Update</th></tr></thead>
                <tbody>
                <?php foreach ($tasks as $task): ?>
                    <tr>
                        <td><strong><?= h($task['title']) ?></strong><small><?= h($task['description']) ?></small></td>
                        <td><?= h($task['assignee']) ?></td>
                        <td><?= h($task['department']) ?></td>
                        <td><span class="status <?= h(strtolower(str_replace(' ', '-', $task['status']))) ?>"><?= h($task['status']) ?></span></td>
                        <td>
                            <form class="inline-form" method="post">
                                <input type="hidden" name="action" value="update_status">
                                <input type="hidden" name="task_id" value="<?= (int)$task['id'] ?>">
                                <select name="status" aria-label="Update task status">
                                    <?php foreach (['Open', 'In progress', 'Done'] as $status): ?>
                                        <option value="<?= h($status) ?>" <?= $status === $task['status'] ? 'selected' : '' ?>><?= h($status) ?></option>
                                    <?php endforeach; ?>
                                </select>
                                <button type="submit">Save</button>
                            </form>
                        </td>
                    </tr>
                <?php endforeach; ?>
                </tbody>
            </table>
        </div>
    </section>

    <section class="panel">
        <div class="panel-heading"><div><p class="eyebrow">NEW ASSIGNMENT</p><h2>Create a task</h2></div></div>
        <form class="task-form" method="post">
            <input type="hidden" name="action" value="create_task">
            <label>Task title<input name="title" required maxlength="160"></label>
            <label>Assigned employee
                <select name="assignee_id" required>
                    <?php foreach ($employees as $employee): ?>
                        <option value="<?= (int)$employee['id'] ?>"><?= h($employee['name']) ?> — <?= h($employee['department']) ?></option>
                    <?php endforeach; ?>
                </select>
            </label>
            <label class="wide">Description<textarea name="description" rows="3"></textarea></label>
            <button type="submit">Create task</button>
        </form>
    </section>
</main>
<script src="chart.min.js"></script>
<script>
new Chart(document.getElementById('taskChart').getContext('2d'), {
    type: 'doughnut',
    data: {
        labels: ['Open', 'In progress', 'Done'],
        datasets: [{ data: [<?= (int)$counts['Open'] ?>, <?= (int)$counts['In progress'] ?>, <?= (int)$counts['Done'] ?>], backgroundColor: ['#e7a34b', '#4c83b8', '#4e9b78'], borderWidth: 0 }]
    },
    options: { responsive: true, legend: { position: 'bottom' }, cutoutPercentage: 68 }
});
</script>
</body>
</html>
