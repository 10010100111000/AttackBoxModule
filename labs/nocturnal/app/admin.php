<?php
require_once __DIR__ . '/bootstrap.php';
$user = require_login();
if ($user['role'] !== 'admin') {
    http_response_code(403);
    exit('Forbidden');
}

if (isset($_GET['source'])) {
    highlight_file(__FILE__);
    echo "\n<hr>\n";
    highlight_file(__DIR__ . '/bootstrap.php');
    exit;
}

$message = '';
if ($_SERVER['REQUEST_METHOD'] === 'POST' && isset($_POST['backup'])) {
    $password = cleanEntry((string)($_POST['password'] ?? ''));
    if ($password === false || $password === '') {
        $message = 'Error: Try another password.';
    } else {
        $backupFile = 'backups/backup_' . date('Y-m-d') . '.zip';
        $logFile = 'backups/backup_' . date('Y-m-d') . '.log';
        // The password is concatenated into a shell command. The blacklist
        // omits line-feed and tab, allowing an additional shell command.
        chdir(NOCTURNAL_ROOT);
        $command = "zip -x './backups/*' -r -P " . $password . " " . $backupFile . " . > " . $logFile . " 2>&1 &";
        exec($command);
        $message = 'Backup job started.';
    }
}
?>
<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Admin Panel</title></head><body>
<h1>Administration</h1><p>Welcome, <?= h($user['username']) ?>.</p>
<p><?= h($message) ?></p>
<form method="post"><label>Backup password <input name="password"></label><button name="backup" value="1">Create backup</button></form>
<p><a href="/admin.php?source=1">View application source</a></p>
<p><a href="/logout.php">Sign out</a></p>
</body></html>
