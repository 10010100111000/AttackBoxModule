<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Management Dashboard</title>
    <link rel="stylesheet" href="/css/site.css">
</head>
<body class="management-page">
<header class="site-header"><a class="brand" href="/">Save the Environment</a><form method="post" action="/logout">@csrf<button class="link-button" type="submit">Logout</button></form></header>
<main class="management-wrap">
    <aside class="side-nav"><span class="eyebrow">Management</span><a class="active" href="/management/dashboard">Dashboard</a><a href="/management/profile">My Profile</a></aside>
    <section class="management-content">
        <p class="eyebrow">Marketing Management Portal</p>
        <h1>Welcome, {{ $user->name }}</h1>
        <p class="muted">Manage your account and profile information.</p>
        <div class="panel-grid">
            <article class="panel"><h2>My Profile</h2><p>View your account details and update your profile picture.</p><a href="/management/profile">Manage profile →</a></article>
            <article class="panel"><h2>Environment Initiative</h2><p>Stay connected with the latest information from our team.</p><a href="/">Visit public website →</a></article>
        </div>
    </section>
</main>
</body>
</html>
