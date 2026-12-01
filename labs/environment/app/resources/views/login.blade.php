<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Member Login | Environment</title>
    <link rel="stylesheet" href="/css/site.css">
</head>
<body class="login-page">
<a class="brand login-brand" href="/">ENVIRONMENT<span>.</span></a>
<main class="login-shell">
    <section class="login-intro">
        <p class="eyebrow">Member area</p>
        <h1>Welcome<br>back.</h1>
        <p>Sign in to manage your profile and stay connected with the Environment Initiative.</p>
        <a href="/">← Back to the public site</a>
    </section>
    <section class="login-card">
        <h2>Sign in to your account</h2>
        <p class="muted">Use your member credentials to continue.</p>
        @if ($errors->any())
            <div class="alert">{{ $errors->first() }}</div>
        @endif
        <form method="post" action="/login">
            @csrf
            <label for="email">Email address</label>
            <input id="email" name="email" type="email" placeholder="name@example.com" required>
            <label for="password">Password</label>
            <input id="password" name="password" type="password" placeholder="Your password" required>
            <input type="hidden" name="remember" value="False">
            <button class="login-button" type="submit">Continue <span>→</span></button>
        </form>
        <p class="small-note">Need help accessing your account? Contact the membership team.</p>
    </section>
</main>
</body>
</html>
