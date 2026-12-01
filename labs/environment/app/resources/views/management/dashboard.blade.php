<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Management Dashboard | Environment</title>
    <link rel="stylesheet" href="/css/site.css">
</head>
<body class="admin-page">
<header class="admin-header"><a class="brand" href="/">ENVIRONMENT<span>.</span></a><form method="post" action="/logout">@csrf<button class="text-button">Sign out</button></form></header>
<main class="admin-shell">
    <aside class="admin-sidebar"><p class="eyebrow">Workspace</p><a class="active" href="/management/dashboard">Overview</a><a href="/management/profile">Profile settings</a></aside>
    <section class="admin-content">
        <p class="eyebrow">Management portal</p>
        <h1>Good day, {{ $user->name }}.</h1>
        <p class="muted">Manage your member details and keep your contact information up to date.</p>
        <div class="dashboard-grid">
            <article class="dashboard-card"><span class="card-icon">✳</span><h2>Your profile</h2><p>Review your personal details and profile picture.</p><a href="/management/profile">Open profile →</a></article>
            <article class="dashboard-card"><span class="card-icon">◎</span><h2>Community updates</h2><p>Stay connected with the latest Environment Initiative news.</p><a href="/">Visit public site →</a></article>
        </div>
    </section>
</main>
</body>
</html>
