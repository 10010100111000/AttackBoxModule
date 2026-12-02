<?php
require_once __DIR__ . '/ui.php';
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
site_head('Administration', $user, 'admin');
?>
<div class="page-heading"><div><span class="eyebrow">WORKSPACE ADMINISTRATION</span><h1>Administration</h1>
<p>Manage workspace data and create encrypted local backups.</p></div></div>
<section class="page-panel">
<h2>Team backup</h2>
<p>Welcome, <?= h($user['username']) ?>. The backup service generates a password-protected ZIP copy of the workspace in the background.</p>
<?php if ($message): ?><p class="notice <?= strpos($message, 'Error:') === 0 ? 'error' : 'success' ?>" role="status"><?= h($message) ?></p><?php endif; ?>
<form method="post">
  <div class="form-field"><label for="password">Backup password</label><input id="password" name="password" type="password" autocomplete="new-password" required></div>
  <button name="backup" value="1">Create backup</button>
</form>
<p class="admin-note">Backups are stored within the local application workspace and are not downloadable from the public website.</p>
</section>
<section class="page-panel"><h2>Developer information</h2>
<p>Inspect the PHP source for the administrative backup process and common support functions.</p>
<a href="/admin.php?source=1">View application source</a>
</section>
<?php site_foot(); ?>
