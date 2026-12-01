<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>My Profile</title>
    <link rel="stylesheet" href="/css/site.css">
</head>
<body class="management-page">
<header class="site-header"><a class="brand" href="/">Save the Environment</a><form method="post" action="/logout">@csrf<button class="link-button" type="submit">Logout</button></form></header>
<main class="management-wrap">
    <aside class="side-nav"><span class="eyebrow">Management</span><a href="/management/dashboard">Dashboard</a><a class="active" href="/management/profile">My Profile</a></aside>
    <section class="management-content">
        <p class="eyebrow">Account</p>
        <h1>My Profile</h1>
        <p class="muted">Manage your personal information and profile picture.</p>
        <div class="profile-summary"><div class="avatar">{{ strtoupper(substr($user->name, 0, 1)) }}</div><div><h2>{{ $user->name }}</h2><p>{{ $user->email }}</p></div></div>
        <section class="panel upload-panel">
            <h2>Profile Picture</h2>
            <p class="muted">Upload an image to update your profile picture.</p>
            <form id="profile-upload" method="post" action="/upload" enctype="multipart/form-data">
                @csrf
                <label for="upload">Choose an image</label>
                <input id="upload" name="upload" type="file" accept="image/png,image/jpeg,image/gif" required>
                <button type="submit">Upload</button>
            </form>
            <p id="upload-result" class="muted" aria-live="polite"></p>
        </section>
    </section>
</main>
<script>
document.getElementById('profile-upload').addEventListener('submit', async (event) => {
    event.preventDefault();
    const form = event.currentTarget;
    const response = await fetch(form.action, {method: 'POST', body: new FormData(form), credentials: 'same-origin'});
    const result = await response.json();
    document.getElementById('upload-result').textContent = result.url || result.error?.message || 'Upload complete';
});
</script>
</body>
</html>
