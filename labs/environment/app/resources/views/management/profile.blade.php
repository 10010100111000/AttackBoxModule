<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Profile Settings | Environment</title>
    <link rel="stylesheet" href="/css/site.css">
</head>
<body class="admin-page">
<header class="admin-header"><a class="brand" href="/">ENVIRONMENT<span>.</span></a><form method="post" action="/logout">@csrf<button class="text-button">Sign out</button></form></header>
<main class="admin-shell">
    <aside class="admin-sidebar"><p class="eyebrow">Workspace</p><a href="/management/dashboard">Overview</a><a class="active" href="/management/profile">Profile settings</a></aside>
    <section class="admin-content">
        <p class="eyebrow">Account</p>
        <h1>Profile settings</h1>
        <p class="muted">Update your profile picture and member details.</p>
        <div class="profile-card">
            <div class="avatar">{{ strtoupper(substr($user->name, 0, 1)) }}</div>
            <div><h2>{{ $user->name }}</h2><p>{{ $user->email }}</p></div>
        </div>
        <section class="upload-card">
            <h2>Profile picture</h2>
            <p class="muted">Choose an image file for your member profile.</p>
            <form id="profile-upload" method="post" action="/upload" enctype="multipart/form-data">
                @csrf
                <label for="upload">Select an image</label>
                <input id="upload" name="upload" type="file" accept="image/*" required>
                <button class="login-button" type="submit">Upload image <span>→</span></button>
                <p class="form-note">PNG, JPEG or GIF. Maximum size follows the current upload policy.</p>
            </form>
            <div id="upload-result" class="muted" aria-live="polite"></div>
        </section>
    </section>
</main>
<script>
document.getElementById('profile-upload').addEventListener('submit', async (event) => {
    event.preventDefault();
    const form = event.currentTarget;
    const response = await fetch(form.action, { method: 'POST', body: new FormData(form), credentials: 'same-origin' });
    const result = await response.json();
    document.getElementById('upload-result').textContent = result.url || result.error?.message || 'Upload complete';
});
</script>
</body>
</html>
