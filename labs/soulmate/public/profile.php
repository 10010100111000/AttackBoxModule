<?php
declare(strict_types=1);
require_once __DIR__ . '/../src/bootstrap.php';

$user = require_login();
$errors = [];

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    if (!csrf_valid()) {
        $errors[] = 'Your form session expired. Please try again.';
    } else {
        $name = trim((string) ($_POST['name'] ?? ''));
        $bio = trim((string) ($_POST['bio'] ?? ''));
        $interests = trim((string) ($_POST['interests'] ?? ''));
        $phone = trim((string) ($_POST['phone'] ?? ''));
        if ($name === '' || strlen($name) > 60) {
            $errors[] = 'Display name is required and must be 60 characters or fewer.';
        }
        if (strlen($bio) > 500 || strlen($interests) > 240 || strlen($phone) > 40) {
            $errors[] = 'One of your profile fields is longer than the allowed limit.';
        }

        $profilePic = $user['profile_pic'] ?? null;
        if (isset($_FILES['profile_pic']) && $_FILES['profile_pic']['error'] !== UPLOAD_ERR_NO_FILE) {
            $upload = $_FILES['profile_pic'];
            if ($upload['error'] !== UPLOAD_ERR_OK || $upload['size'] > 2 * 1024 * 1024) {
                $errors[] = 'Choose an image smaller than 2 MB.';
            } else {
                $finfo = new finfo(FILEINFO_MIME_TYPE);
                $mime = $finfo->file($upload['tmp_name']);
                $types = [
                    'image/jpeg' => 'jpg',
                    'image/png' => 'png',
                    'image/gif' => 'gif',
                    'image/webp' => 'webp',
                ];
                if (!isset($types[$mime])) {
                    $errors[] = 'Only JPEG, PNG, GIF and WebP profile images are accepted.';
                } else {
                    $filename = bin2hex(random_bytes(16)) . '.' . $types[$mime];
                    $destination = SOULMATE_ROOT . '/public/assets/images/profiles/' . $filename;
                    if (!is_uploaded_file($upload['tmp_name']) || !move_uploaded_file($upload['tmp_name'], $destination)) {
                        $errors[] = 'The image could not be saved. Please try again.';
                    } else {
                        $profilePic = 'assets/images/profiles/' . $filename;
                    }
                }
            }
        }

        if ($errors === []) {
            db()->prepare(
                'UPDATE users SET name = :name, bio = :bio, interests = :interests,
                 phone = :phone, profile_pic = :profile_pic WHERE id = :id'
            )->execute([
                ':name' => $name,
                ':bio' => $bio,
                ':interests' => $interests,
                ':phone' => $phone,
                ':profile_pic' => $profilePic,
                ':id' => (int) $user['id'],
            ]);
            flash('Your profile changes have been saved.', 'success');
            header('Location: /profile.php');
            exit;
        }
        $user = array_merge($user, [
            'name' => $name ?? $user['name'],
            'bio' => $bio ?? $user['bio'],
            'interests' => $interests ?? $user['interests'],
            'phone' => $phone ?? $user['phone'],
            'profile_pic' => $profilePic,
        ]);
    }
}

render_header('My profile');
?>
<section class="profile-editor">
    <div class="profile-editor-heading"><p class="eyebrow">Your space</p><h1>Make it feel like you.</h1><p>A few details help people get to know the person behind the profile.</p></div>
    <div class="profile-editor-grid">
        <div class="profile-preview">
            <?php if (!empty($user['profile_pic'])): ?>
                <img src="/<?= h((string) $user['profile_pic']) ?>" alt="Your profile picture" class="profile-preview-image">
            <?php else: ?>
                <div class="profile-preview-placeholder"><?= h(strtoupper(substr((string) ($user['name'] ?: $user['username']), 0, 1))) ?></div>
            <?php endif; ?>
            <h2><?= h((string) ($user['name'] ?: $user['username'])) ?></h2><p>@<?= h((string) $user['username']) ?></p>
            <span class="profile-status"><span></span> Community member</span>
        </div>
        <form class="form-card profile-form" method="post" enctype="multipart/form-data" action="/profile.php">
            <h2>Profile details</h2>
            <?php foreach ($errors as $error): ?><div class="field-error"><?= h($error) ?></div><?php endforeach; ?>
            <input type="hidden" name="csrf_token" value="<?= h(csrf_token()) ?>">
            <label>Display name<input name="name" maxlength="60" required value="<?= h((string) ($user['name'] ?? '')) ?>"></label>
            <label>A little about you<textarea name="bio" rows="4" maxlength="500" placeholder="What do you enjoy talking about?"><?= h((string) ($user['bio'] ?? '')) ?></textarea></label>
            <label>Interests<input name="interests" maxlength="240" value="<?= h((string) ($user['interests'] ?? '')) ?>" placeholder="Music, hiking, cooking..."></label>
            <label>Phone <span class="optional-label">optional</span><input name="phone" maxlength="40" value="<?= h((string) ($user['phone'] ?? '')) ?>"></label>
            <label>Profile picture<input type="file" name="profile_pic" accept="image/jpeg,image/png,image/gif,image/webp"></label>
            <p class="field-help">JPEG, PNG, GIF or WebP. Maximum 2 MB.</p>
            <button class="button button-primary button-wide" type="submit">Save profile</button>
        </form>
    </div>
</section>
<?php render_footer(); ?>
