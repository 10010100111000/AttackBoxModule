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
        <div class="profile-summary">@if($user->avatar_path)
                <img id="profile-avatar" class="avatar-image" src="{{ $user->avatar_path }}" alt="{{ $user->name }} profile picture">
            @else
                <div id="profile-avatar" class="avatar">{{ strtoupper(substr($user->name, 0, 1)) }}</div>
            @endif<div><h2>{{ $user->name }}</h2><p>{{ $user->email }}</p></div></div>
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
    const status = document.getElementById('upload-result');
    const button = form.querySelector('button[type="submit"]');
    button.disabled = true;
    status.textContent = 'Uploading image…';
    try {
        const response = await fetch(form.action, {method: 'POST', body: new FormData(form), credentials: 'same-origin'});
        const result = await response.json();
        if (!response.ok || !result.url) {
            throw new Error(result.error?.message || 'The image upload failed.');
        }

        const save = new FormData();
        save.append('_token', form.querySelector('input[name="_token"]').value);
        save.append('url', result.url);
        const savedResponse = await fetch('/management/profile/avatar', {
            method: 'POST', body: save, credentials: 'same-origin'
        });
        const saved = await savedResponse.json();
        if (!savedResponse.ok || !saved.url) {
            throw new Error(saved.error?.message || 'The profile picture could not be saved.');
        }

        let avatar = document.getElementById('profile-avatar');
        if (avatar.tagName !== 'IMG') {
            const image = document.createElement('img');
            image.id = 'profile-avatar';
            image.className = 'avatar-image';
            image.alt = 'Profile picture';
            avatar.replaceWith(image);
            avatar = image;
        }
        avatar.src = saved.url;
        status.textContent = 'Profile picture updated.';
    } catch (error) {
        status.textContent = error.message || 'The upload service is unavailable.';
    } finally {
        button.disabled = false;
    }
});
</script>
</body>
</html>
