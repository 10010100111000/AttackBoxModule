<?php
require_once __DIR__ . '/vendor/autoload.php';
session_start();

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    try {
        $client = new MongoDB\\Client("mongodb://localhost:27017");
        $collection = $client->mango->users;

        // Recovered from the original host's public index.php excerpt.
        $user = $collection->find(array(
            "username" => $_POST['username'],
            "password" => $_POST['password']
        ));

        foreach ($user as $obj) {
            $_SESSION['username'] = $obj['username'];
            header('location: home.php');
        }
    } catch (Throwable $e) {
        // Keep database exceptions out of the public login response.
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
<body>
    <div class="container">
        <div class="left-section">
            <div class="header">
                <h1 class="animation a1">Welcome Back!</h1>
                <h4 class="animation a2">Log in for ordering Sweet &amp; Juicy Mango.</h4>
            </div>
            <form class="form" method="post" action="/">
                <input type="username" name="username" class="form-field animation a3" placeholder="Username" autocomplete="username">
                <input type="password" name="password" class="form-field animation a4" placeholder="Password" autocomplete="current-password">
                <p class="animation a5"><a href="#">Forgot Password</a></p>
                <button class="animation a6" type="submit" name="login" value="login">LOGIN</button>
            </form>
        </div>
        <div class="right-section" role="img" aria-label="Mangoes"></div>
    </div>
</body>
</html>
