<?php
require __DIR__ . '/../../app/bootstrap.php';

$customerId = isset($_SESSION['customer_id']) ? (int) $_SESSION['customer_id'] : 0;
if ($customerId < 1) {
    header('Location: /account/login.php', true, 302);
    exit;
}

$defaultPreferences = [
    'theme' => 'light',
    'widgets' => ['orders', 'support'],
];
if (!isset($_SESSION['dashboard_preferences']) || !is_array($_SESSION['dashboard_preferences'])) {
    $_SESSION['dashboard_preferences'] = $defaultPreferences;
}

$notice = '';
$error = '';
$allowedWidgets = ['orders', 'support', 'saved-items'];

if (isset($_GET['download']) && $_GET['download'] === 'serialized') {
    $current = $_SESSION['dashboard_preferences'];
    $backup = new DashboardPreferences(
        is_scalar($current['theme'] ?? null) ? (string) $current['theme'] : 'light',
        is_array($current['widgets'] ?? null) ? $current['widgets'] : []
    );
    header('Content-Type: application/octet-stream');
    header('Content-Disposition: attachment; filename="northstar-preferences.prefs"');
    echo serialize($backup);
    exit;
}

if (isset($_GET['download']) && $_GET['download'] === 'json') {
    $current = $_SESSION['dashboard_preferences'];
    $payload = json_encode([
        'theme' => is_scalar($current['theme'] ?? null) ? (string) $current['theme'] : 'light',
        'widgets' => is_array($current['widgets'] ?? null) ? $current['widgets'] : [],
    ], JSON_PRETTY_PRINT | JSON_UNESCAPED_SLASHES);
    header('Content-Type: application/json; charset=utf-8');
    header('Content-Disposition: attachment; filename="northstar-preferences.json"');
    echo $payload === false ? '{}' : $payload;
    exit;
}

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $upload = $_FILES['backup_file'] ?? null;
    if (!is_array($upload) || ($upload['error'] ?? UPLOAD_ERR_NO_FILE) !== UPLOAD_ERR_OK) {
        $error = 'Choose a valid backup file to restore.';
        http_response_code(400);
    } elseif ((int) ($upload['size'] ?? 0) > 131072 || !is_uploaded_file((string) $upload['tmp_name'])) {
        $error = 'The backup file is too large or was not uploaded correctly.';
        http_response_code(400);
    } else {
        $extension = strtolower(pathinfo((string) $upload['name'], PATHINFO_EXTENSION));
        $payload = file_get_contents((string) $upload['tmp_name']);

        try {
            if ($payload === false) {
                throw new RuntimeException('Unable to read the uploaded backup.');
            }

            if ($extension === 'json') {
                $decoded = json_decode($payload, true);
                $theme = is_array($decoded) ? ($decoded['theme'] ?? null) : null;
                $widgets = is_array($decoded) ? ($decoded['widgets'] ?? null) : null;
                if (
                    !is_string($theme)
                    || !in_array($theme, ['light', 'dark'], true)
                    || !is_array($widgets)
                    || count($widgets) > 5
                ) {
                    throw new RuntimeException('The JSON preferences backup has an invalid schema.');
                }
                foreach ($widgets as $widget) {
                    if (!is_string($widget) || !in_array($widget, $allowedWidgets, true)) {
                        throw new RuntimeException('The JSON preferences backup contains an unknown widget.');
                    }
                }
                $_SESSION['dashboard_preferences'] = [
                    'theme' => $theme,
                    'widgets' => array_values($widgets),
                ];
                $notice = 'Preferences restored from validated JSON.';
            } elseif ($extension === 'prefs') {
                // Intentionally vulnerable: untrusted serialized data is instantiated before type checking.
                $restored = @unserialize($payload);
                if (!$restored instanceof DashboardPreferences) {
                    throw new RuntimeException('The serialized preferences backup has an unsupported object type.');
                }
                $notice = 'Preferences restored from a serialized backup.';
            } elseif ($extension === 'phar') {
                // PHP 7.4 parses PHAR metadata while opening the archive through its stream wrapper.
                // file_exists() is intentionally sufficient to trigger the metadata deserialization path.
                $archivePath = sys_get_temp_dir() . '/northstar-preferences-' . bin2hex(random_bytes(12)) . '.phar';
                if (!move_uploaded_file((string) $upload['tmp_name'], $archivePath)) {
                    throw new RuntimeException('Unable to stage the uploaded preferences archive.');
                }
                $manifestPath = 'phar://' . $archivePath . '/manifest.json';
                if (!@file_exists($manifestPath)) {
                    throw new RuntimeException('The preferences archive does not contain a manifest.');
                }
                $manifest = @file_get_contents($manifestPath);
                if ($manifest === false) {
                    throw new RuntimeException('Unable to read the preferences archive manifest.');
                }
                $notice = 'PHAR manifest inspected and archive metadata processed.';
            } else {
                throw new RuntimeException('Supported backup formats are JSON, PREFS and PHAR.');
            }
        } catch (Throwable $exception) {
            error_log('Dashboard preference restore failed: ' . $exception->getMessage());
            $error = 'The preferences backup could not be restored.';
            http_response_code(400);
        } finally {
            if (isset($archivePath) && is_file($archivePath)) {
                @unlink($archivePath);
            }
        }
    }
}

$current = $_SESSION['dashboard_preferences'];
$theme = is_scalar($current['theme'] ?? null) ? (string) $current['theme'] : '[invalid]';
$widgets = [];
if (is_array($current['widgets'] ?? null)) {
    foreach ($current['widgets'] as $widget) {
        $widgets[] = is_scalar($widget) ? (string) $widget : '[non-scalar]';
    }
}

lab_render_header('Dashboard preferences');
?>
<div class="row">
    <div class="col-lg-8">
        <div class="card">
            <div class="card-body">
                <h1 class="h2 mb-2">Dashboard preferences</h1>
                <p class="text-secondary">Export your dashboard layout or restore a previous backup.</p>
                <?php if ($notice !== ''): ?>
                    <div class="alert alert-success"><?= lab_e($notice) ?></div>
                <?php endif; ?>
                <?php if ($error !== ''): ?>
                    <div class="alert alert-warning"><?= lab_e($error) ?></div>
                <?php endif; ?>
                <p class="mb-1"><strong>Current theme:</strong> <?= lab_e($theme) ?></p>
                <p class="mb-3"><strong>Widgets:</strong> <?= lab_e(implode(', ', $widgets)) ?></p>
                <div class="d-flex flex-wrap gap-2 mb-4">
                    <a class="btn btn-outline-primary" href="/account/preferences.php?download=json">Download JSON backup</a>
                    <a class="btn btn-outline-secondary" href="/account/preferences.php?download=serialized">Download legacy serialized backup</a>
                </div>
                <form method="post" enctype="multipart/form-data">
                    <div class="mb-3">
                        <label class="form-label" for="backup_file">Restore backup</label>
                        <input class="form-control" id="backup_file" name="backup_file" type="file" accept=".json,.prefs,.phar" required>
                        <div class="form-hint">Supported formats: validated JSON, legacy PREFS and PHAR archives.</div>
                    </div>
                    <button class="btn btn-primary" type="submit">Restore preferences</button>
                </form>
            </div>
        </div>
        <div class="mt-3">
            <a class="btn btn-outline-secondary" href="/account/index.php">Back to account</a>
        </div>
    </div>
</div>
<?php lab_render_footer(); ?>
