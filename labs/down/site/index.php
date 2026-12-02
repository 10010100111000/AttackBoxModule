<?php
/*
 * Independent, explicitly vulnerable reconstruction of the publicly documented
 * Down URL checker. Real system curl and netcat are executed; no simulated RCE.
 * The original application's complete upstream source is not publicly available.
 */
$expert = isset($_GET['expertmode']) && $_GET['expertmode'] === 'tcp';
$result = '';
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    if ($expert && isset($_POST['ip'], $_POST['port'])) {
        $ip = trim((string)$_POST['ip']);
        $port = trim((string)$_POST['port']);
        // The original bug: validation uses intval(), execution uses raw input.
        $validIp = filter_var($ip, FILTER_VALIDATE_IP);
        $validPort = filter_var(intval($port), FILTER_VALIDATE_INT);
        if ($validIp && $validPort) {
            $output = [];
            $rc = 255;
            $command = escapeshellcmd("/bin/nc -vz $ip $port");
            exec($command . " 2>&1", $output, $rc);
            $result = $rc === 0 ? "Port reachable.\n" : "Port is refused.\n";
            $result .= implode("\n", $output);
        } else {
            $result = 'Please enter a valid IP and port.';
        }
    } elseif (isset($_POST['url'])) {
        $url = trim((string)$_POST['url']);
        // Deliberately checks only the beginning, as in the original source.
        if (preg_match('|^https?://|', $url)) {
            $output = [];
            $rc = 255;
            // escapeshellcmd does not quote URL arguments; curl can receive
            // multiple URLs, including a second file:// argument.
            $command = escapeshellcmd("/usr/bin/curl -s --max-time 4 $url");
            exec($command . " 2>&1", $output, $rc);
            $result = $rc === 0 ? "It is up. It's just you!\n" : "It is down for everyone!\n";
            if ($rc === 0) {
                $result .= implode("\n", $output);
            }
        } else {
            $result = 'Only protocols http or https allowed.';
        }
    }
}
?>
<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Is it down or just me?</title><link rel="stylesheet" href="/style.css"></head>
<body>
<header><span class="status-dot"></span><strong>Is it down or just me?</strong></header>
<main>
<div class="eyebrow">NETWORK STATUS CHECKER</div>
<h1><?= $expert ? 'Is the port refused, or is it just you?' : 'Is that website down, or is it just you?' ?></h1>
<p class="lead">Check the availability of a remote service directly from our monitoring node.</p>
<form action="<?= $expert ? '/index.php?expertmode=tcp' : '/index.php' ?>" method="post">
<?php if ($expert): ?>
<label for="ip">Server IP address</label><input required type="text" name="ip" id="ip" placeholder="127.0.0.1" value="<?= htmlspecialchars((string)($_POST['ip'] ?? ''), ENT_QUOTES, 'UTF-8') ?>">
<label for="port">Port</label><input required type="number" name="port" id="port" placeholder="80" min="1" max="65535">
<button type="submit">Check port</button>
<?php else: ?>
<label for="url">Website URL</label><input required type="url" name="url" id="url" placeholder="https://example.org" value="<?= htmlspecialchars((string)($_POST['url'] ?? ''), ENT_QUOTES, 'UTF-8') ?>">
<button type="submit">Check availability</button>
<?php endif; ?>
</form>
<?php if ($result !== ''): ?><div class="result"><div class="result-title">CHECK RESULT</div><pre><?= htmlspecialchars($result, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8') ?></pre></div><?php endif; ?>
<footer>Powered by our network diagnostics service · © Down Monitor</footer>
</main>
</body>
</html>
