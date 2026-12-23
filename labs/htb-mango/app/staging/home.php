<?php
session_start();

if (!isset($_SESSION['username'])) {
    header('Location: /', true, 302);
    exit;
}

$serviceReference = null;
try {
    require_once __DIR__ . '/vendor/autoload.php';
    $client = new MongoDB\Client('mongodb://127.0.0.1:27017');
    $account = $client->mango->users->findOne(['username' => $_SESSION['username']]);
    if ($account !== null && isset($account->service_reference)) {
        $serviceReference = $account->service_reference;
    }
} catch (Throwable $e) {
    // Keep the original under-construction response independent of DB errors.
}
?>
<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Under Plantation</title>
    <link rel="stylesheet" href="/assets/site.css">
</head>
<body class="plantation-page">
    <main class="plantation">
        <div class="gears" aria-hidden="true">⚙ ⚙</div>
        <h1>Under Plantation</h1>
        <p>Sorry for the inconvenience. We just started farming!</p>
        <p>To contact us in the meantime please email: admin@mango.ttp</p>
        <p>We rarely look at our inboxes.</p>
        <?php if ($_SESSION['username'] === 'admin' && $serviceReference !== null): ?>
            <p class="service-reference">Internal service reference: <strong><?php echo htmlspecialchars((string) $serviceReference, ENT_QUOTES, 'UTF-8'); ?></strong></p>
        <?php endif; ?>
    </main>
</body>
</html>
