<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Marketing Management Portal</title>
    <link rel="stylesheet" href="/css/site.css">
</head>
<body class="login-page">
<header class="site-header"><a class="brand" href="/">Save the Environment</a><a href="/">Back to website</a></header>
<main class="login-wrap">
    <section class="login-card">
        <p class="eyebrow">Environment Initiative</p>
        <h1>Marketing Management Portal</h1>
        <p class="muted">Sign in to manage your member profile.</p>
        @if ($errors->any())
            <div class="error-message">{{ $errors->first() }}</div>
        @endif
        <form method="post" action="/login">
            @csrf
            <label for="email">Email</label>
            <input id="email" name="email" type="email" placeholder="Email address" required>
            <label for="password">Password</label>
            <input id="password" name="password" type="password" placeholder="Password" required>
            <input type="hidden" name="remember" value="False">
            <button type="submit">Login</button>
        </form>
    </section>
</main>
</body>
</html>
