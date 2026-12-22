<?php
function h($value) {
    return htmlspecialchars((string)$value, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
}

function check_site($url) {
    $handle = curl_init();
    curl_setopt($handle, CURLOPT_URL, $url);
    curl_setopt($handle, CURLOPT_USERAGENT, 'siteisup.ttp monitor');
    curl_setopt($handle, CURLOPT_HEADER, true);
    curl_setopt($handle, CURLOPT_FOLLOWLOCATION, true);
    curl_setopt($handle, CURLOPT_RETURNTRANSFER, true);
    curl_setopt($handle, CURLOPT_SSL_VERIFYHOST, 0);
    curl_setopt($handle, CURLOPT_SSL_VERIFYPEER, false);
    curl_setopt($handle, CURLOPT_CONNECTTIMEOUT, 2);
    curl_setopt($handle, CURLOPT_TIMEOUT, 4);
    $response = curl_exec($handle);
    $info = curl_getinfo($handle);
    $error = curl_error($handle);
    curl_close($handle);

    return array(
        'ok' => ($response !== false && (int)$info['http_code'] >= 200 && (int)$info['http_code'] < 400),
        'status' => (int)$info['http_code'],
        'response' => ($response === false ? $error : $response),
    );
}

$submitted = isset($_POST['site']) ? trim($_POST['site']) : '';
$debug = isset($_POST['debug']);
$result = null;
$error = '';

if ($_SERVER['REQUEST_METHOD'] === 'POST' && $submitted !== '') {
    if (preg_match('/^(file|data|ftp):\\/\\//i', $submitted)) {
        $error = 'Hacking attempt was detected !';
    } elseif (!filter_var($submitted, FILTER_VALIDATE_URL) ||
              !preg_match('/^https?:\\/\\//i', $submitted)) {
        $error = 'Please enter a valid HTTP or HTTPS URL.';
    } else {
        $result = check_site($submitted);
    }
}
?>
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Is my Website up?</title>
  <link rel="stylesheet" href="/style.css">
</head>
<body>
  <main class="shell">
    <header class="masthead">
      <div class="brand-mark">UP<span>?</span></div>
      <div>
        <p class="eyebrow">SITE MONITORING / PUBLIC BETA</p>
        <h1>Is my Website up?</h1>
        <p class="subtitle">A quick availability check for websites you manage.</p>
      </div>
    </header>

    <section class="panel">
      <h2>Check a website</h2>
      <p class="muted">Enter a public HTTP or HTTPS address to inspect its current response.</p>
      <form method="post" action="/">
        <label for="site">Website URL</label>
        <div class="input-row">
          <input id="site" name="site" type="url" placeholder="https://example.com" value="<?= h($submitted) ?>" required>
          <button type="submit">Check status</button>
        </div>
        <label class="check-option"><input type="checkbox" name="debug" value="1" <?= $debug ? 'checked' : '' ?>> Show response details</label>
      </form>
      <?php if ($error !== ''): ?>
        <div class="notice error"><?= h($error) ?></div>
      <?php elseif ($result !== null): ?>
        <div class="notice <?= $result['ok'] ? 'success' : 'error' ?>">
          <strong><?= h($submitted) ?></strong>
          <span><?= $result['ok'] ? 'is up.' : 'seems to be down.' ?></span>
          <small>HTTP status: <?= (int)$result['status'] ?></small>
        </div>
        <?php if ($debug): ?>
          <label for="debug-output">Debug response</label>
          <textarea id="debug-output" rows="12" readonly><?= h($result['response']) ?></textarea>
        <?php endif; ?>
      <?php endif; ?>
    </section>

    <footer>siteisup.ttp <span>·</span> Public beta</footer>
  </main>
</body>
</html>
