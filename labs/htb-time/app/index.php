<?php
declare(strict_types=1);

if ($_SERVER['REQUEST_METHOD'] === 'POST' && isset($_POST['data'])) {
    header('Content-Type: application/json; charset=utf-8');
    $data = (string)$_POST['data'];
    if (strlen($data) > 1048576) {
        http_response_code(413);
        echo json_encode(['ok' => false, 'message' => 'Input is too large']);
        exit;
    }

    if (isset($_POST['mode']) && $_POST['mode'] === '2') {
        $filename = tempnam('/dev/shm', 'payload');
        if ($filename === false || file_put_contents($filename, $data) === false) {
            if (is_string($filename)) {
                @unlink($filename);
            }
            http_response_code(503);
            echo json_encode(['ok' => false, 'message' => 'Unable to prepare validation input']);
            exit;
        }

        $cmdout = [];
        $ret = 1;
        exec('/usr/bin/jruby /opt/json_project/parse.rb ' . escapeshellarg($filename) . ' 2>&1', $cmdout, $ret);
        @unlink($filename);
        $message = $ret === 0
            ? 'Validation successful!'
            : 'Validation failed: ' . ($cmdout[1] ?? $cmdout[0] ?? 'Validator returned no result');
        echo json_encode(['ok' => $ret === 0, 'message' => $message], JSON_UNESCAPED_SLASHES | JSON_INVALID_UTF8_SUBSTITUTE);
        exit;
    }

    $json_pretty = json_encode(json_decode($data), JSON_PRETTY_PRINT);
    echo json_encode([
        'ok' => $json_pretty !== false,
        'formatted' => $json_pretty === false ? 'null' : $json_pretty,
        'message' => $json_pretty === false ? json_last_error_msg() : 'JSON formatted successfully.'
    ], JSON_UNESCAPED_SLASHES | JSON_INVALID_UTF8_SUBSTITUTE);
    exit;
}
?>
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Online JSON parser</title>
  <link rel="stylesheet" href="/assets/app.css">
  <script src="/assets/app.js" defer></script>
</head>
<body>
  <main class="page">
    <header class="page-heading">
      <h1>ONLINE JSON BEAUTIFIER &amp; VALIDATOR</h1>
      <p>Format and validate JSON data.</p>
    </header>

    <form id="parser-form" method="post">
      <div class="field mode-field">
        <label for="mode">Select operation</label>
        <select id="mode" name="mode">
          <option value="1">Beautify</option>
          <option value="2">Validate (beta!)</option>
        </select>
      </div>

      <div class="field">
        <label for="json-input">Input</label>
        <textarea id="json-input" name="data" spellcheck="false" autocomplete="off" autocapitalize="off" placeholder="Paste JSON data here..."></textarea>
      </div>

      <div class="form-actions">
        <button id="process" type="submit">PROCESS</button>
      </div>

      <div class="field output-field">
        <label for="json-output">Output</label>
        <textarea id="json-output" readonly spellcheck="false" aria-live="polite">Output goes here!</textarea>
        <p id="result-state" class="result-state" aria-live="polite"></p>
      </div>
    </form>

    <footer>Online JSON parser</footer>
  </main>
</body>
</html>
