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
    if (preg_match('/^(file|data|ftp):\/\//i', $submitted)) {
        $error = 'Hacking attempt was detected !';
    } elseif (!filter_var($submitted, FILTER_VALIDATE_URL) ||
              !preg_match('/^https?:\/\//i', $submitted)) {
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
  <link rel="stylesheet" href="/vendor/bootstrap.min.css">
  <link rel="stylesheet" href="/style.css">
</head>
<body class="bg-light">
  <nav class="navbar navbar-light bg-white border-bottom">
    <div class="container">
      <a class="navbar-brand mb-0" href="/">Is my Website up?</a>
      <span class="navbar-text small">Site availability checker</span>
    </div>
  </nav>

  <main class="container py-5">
    <div class="row justify-content-center">
      <div class="col-lg-8">
        <h1 class="h2 mb-2">Is my Website up?</h1>
        <p class="text-muted mb-4">Check the availability of a website from our monitoring node.</p>

        <section class="card">
          <div class="card-body p-4">
            <form method="post" action="/">
              <div class="form-group">
                <label for="site">Website URL</label>
                <input id="site" name="site" type="url" class="form-control"
                       placeholder="https://example.com" value="<?= h($submitted) ?>" required>
                <small class="form-text text-muted">Enter a complete HTTP or HTTPS address.</small>
              </div>
              <div class="form-check mb-3">
                <input class="form-check-input" type="checkbox" id="debug" name="debug" value="1" <?= $debug ? 'checked' : '' ?>>
                <label class="form-check-label" for="debug">Show response details</label>
              </div>
              <button type="submit" class="btn btn-primary">Check status</button>
            </form>

            <?php if ($error !== ''): ?>
              <div class="alert alert-danger mt-4 mb-0"><?= h($error) ?></div>
            <?php elseif ($result !== null): ?>
              <div class="alert <?= $result['ok'] ? 'alert-success' : 'alert-warning' ?> mt-4 mb-0">
                <strong><?= h($submitted) ?></strong>
                <?= $result['ok'] ? 'is up.' : 'seems to be down.' ?>
                <div class="small mt-1">HTTP status: <?= (int)$result['status'] ?></div>
              </div>
              <?php if ($debug): ?>
                <div class="form-group mt-3 mb-0">
                  <label for="debug-output">Response details</label>
                  <textarea id="debug-output" class="form-control" rows="8" readonly><?= h($result['response']) ?></textarea>
                </div>
              <?php endif; ?>
            <?php endif; ?>
          </div>
        </section>

        <footer class="site-footer text-muted small mt-4">
          siteisup.ttp <span class="mx-1">·</span> Public beta
        </footer>
      </div>
    </div>
  </main>
</body>
</html>
