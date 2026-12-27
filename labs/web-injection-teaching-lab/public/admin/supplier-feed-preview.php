<?php
require dirname(__DIR__, 2) . '/app/bootstrap.php';
lab_require_admin();

$feedUrl = isset($_POST['feed_url']) && is_string($_POST['feed_url'])
    ? trim($_POST['feed_url'])
    : '';
$responseBody = '';
$responseStatus = '';
$responseTruncated = false;
$error = '';

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    // The import preview requests the address entered for this supplier feed.
    $requestUrl = $feedUrl;
    $parts = parse_url($requestUrl);
    if (!is_array($parts) || !isset($parts['scheme'], $parts['host']) || !in_array(strtolower($parts['scheme']), ['http', 'https'], true)) {
        $error = 'Enter a complete supplier feed address.';
    }

    if ($error === '') {
        $context = stream_context_create([
            'http' => [
                'timeout' => 3,
                'ignore_errors' => true,
                'follow_location' => 1,
                'max_redirects' => 2,
            ],
            'https' => [
                'timeout' => 3,
                'ignore_errors' => true,
                'follow_location' => 1,
                'max_redirects' => 2,
            ],
        ]);
        $feedStream = @fopen($requestUrl, 'rb', false, $context);
        if ($feedStream === false) {
            $error = 'The supplier endpoint could not be reached.';
        } else {
            $body = stream_get_contents($feedStream, 4097);
            fclose($feedStream);
            if ($body === false) {
                $error = 'The supplier feed could not be read.';
            } else {
                $responseTruncated = strlen($body) > 4096;
                $responseBody = substr($body, 0, 4096);
                foreach (($http_response_header ?? []) as $header) {
                    if (preg_match('/^HTTP\/\S+\s+\d{3}/', $header, $matches)) {
                        $responseStatus = $matches[0];
                        break;
                    }
                }
            }
        }
    }
}

lab_render_header('Supplier feed preview');
?>
<div class="row justify-content-center">
    <div class="col-lg-9">
        <div class="card">
            <div class="card-body">
                <h1 class="h2 mb-2">Supplier feed preview</h1>
                <p class="text-secondary">Preview the latest supplier stock feed before applying its availability to the catalog.</p>
                <?php if ($error !== ''): ?>
                    <div class="alert alert-warning"><?= lab_e($error) ?></div>
                <?php endif; ?>
                <form method="post">
                    <div class="mb-3">
                        <label class="form-label" for="feed_url">Supplier feed address</label>
                        <input class="form-control font-monospace" id="feed_url" name="feed_url" value="<?= lab_e($feedUrl) ?>" placeholder="https://feeds.vendor.example/stock.json" required>
                        <div class="form-hint">Enter the address listed in the supplier's integration details.</div>
                    </div>
                    <button class="btn btn-primary" type="submit">Preview feed</button>
                </form>
            </div>
        </div>
        <?php if ($responseBody !== ''): ?>
            <div class="card mt-3">
                <div class="card-header"><h2 class="card-title mb-0">Feed import preview <?= lab_e($responseStatus) ?></h2></div>
                <div class="card-body">
                    <pre class="mb-0"><?= lab_e($responseBody) ?></pre>
                    <?php if ($responseTruncated): ?>
                        <div class="form-hint mt-2">Preview limited to the first 4 KB.</div>
                    <?php endif; ?>
                </div>
            </div>
        <?php endif; ?>
        <div class="mt-3">
            <a class="btn btn-outline-secondary" href="/admin/products.php">Back to catalog</a>
        </div>
    </div>
</div>
<?php lab_render_footer(); ?>
