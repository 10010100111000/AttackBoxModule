<?php
require_once __DIR__ . '/session.php';
require_once __DIR__ . '/config.php';
$records = mysqli_query($db, "SELECT message FROM notices ORDER BY id LIMIT 1");
$notice = $records && mysqli_num_rows($records) ? mysqli_fetch_assoc($records)['message'] : '';
$output = [];
$return = 0;
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $command = (string)($_POST['command'] ?? '');
    $host = (string)($_POST['host'] ?? '');
    // As in original Cronos, this calls actual OS utilities with untrusted arguments.
    exec($command . ' ' . $host, $output, $return);
}
?>
<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <title>Net Tool v0.1</title>
</head>
<body>
<h1>Net Tool v0.1</h1>
<form method="POST" action="">
    <select name="command">
        <option value="traceroute">traceroute</option>
        <option value="ping -c 1">ping</option>
    </select>
    <input type="text" name="host" value="8.8.8.8" required>
    <input type="submit" value="Execute!">
</form>
<br>
<?php if ($notice): ?>
    <p><strong>Service notice:</strong> <?= htmlspecialchars($notice, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8') ?></p>
<?php endif; ?>
<?php if ($_SERVER['REQUEST_METHOD'] === 'POST'): ?>
    <pre><?= htmlspecialchars(implode("\n", $output), ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8') ?></pre>
<?php endif; ?>
<p><a href="logout.php">Sign Out</a></p>
</body>
</html>
