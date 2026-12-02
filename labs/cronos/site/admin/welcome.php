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
<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Cronos Net Tool v0.1</title>
<meta name="viewport" content="width=device-width,initial-scale=1"><link rel="stylesheet" href="/style.css"></head>
<body><main class="panel wide"><div class="brand">Cronos <span>Network Tools</span></div>
<p class="muted">Welcome to the administration portal.</p>
<?php if ($notice): ?><aside class="notice"><?= htmlspecialchars($notice, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8') ?></aside><?php endif; ?>
<h1>Net Tool v0.1</h1><form action="/welcome.php" method="post">
<label>Tool</label><select name="command"><option value="traceroute">traceroute</option><option value="ping -c 1">ping</option></select>
<label>Target host</label><input name="host" placeholder="127.0.0.1" required><button type="submit">Execute</button></form>
<?php if ($_SERVER['REQUEST_METHOD'] === 'POST'): ?><section class="result"><strong>Command output</strong><pre><?= htmlspecialchars(implode("\n", $output), ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8') ?></pre></section><?php endif; ?>
<p class="logout"><a href="/logout.php">Log out</a></p></main></body></html>
