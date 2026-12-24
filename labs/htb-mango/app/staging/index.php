<?php
session_start();

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    try {
        require_once __DIR__ . '/vendor/autoload.php';

        $client = new MongoDB\Client('mongodb://127.0.0.1:27017');
        $filter = [
            'username' => $_POST['username'] ?? '',
            'password' => $_POST['password'] ?? ''
        ];

        // The original application passes request values directly to MongoDB.
        // Do not coerce arrays or remove query operators: this is the intended flaw.
        // Match the original application: iterate the find() cursor rather than
        // selecting a single document. When an operator matches both records,
        // the final matching username becomes the authenticated session identity.
        $matchedUsername = null;
        foreach ($client->mango->users->find($filter) as $account) {
            $matchedUsername = $account->username;
        }

        if ($matchedUsername !== null) {
            $_SESSION['username'] = $matchedUsername;
            header('Location: home.php', true, 302);
            exit;
        }
    } catch (Throwable $e) {
        // The original login page does not disclose database exceptions.
    }
}
?>
<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Mango | Sweet &amp; Juicy</title>
    <link rel="stylesheet" href="/assets/site.css">
</head>
<body class="login-page">
    <main class="login-shell">
        <section class="login-panel">
            <div class="login-content">
                <h1>Welcome Back!</h1>
                <p>Log in for ordering Sweet &amp; Juicy Mango.</p>
                <form method="post" action="/">
                    <label class="sr-only" for="username">Username</label>
                    <input id="username" name="username" type="text" placeholder="Username" autocomplete="username">
                    <label class="sr-only" for="password">Password</label>
                    <input id="password" name="password" type="password" placeholder="Password" autocomplete="current-password">
                    <div class="forgot-row"><a href="#">Forgot Password</a></div>
                    <button type="submit" name="login" value="login">LOGIN</button>
                </form>
            </div>
        </section>
        <aside class="fruit-panel" aria-label="Mango fruit illustration">
            <img src="/assets/mango.svg" alt="A basket of ripe mangoes">
        </aside>
    </main>
</body>
</html>
