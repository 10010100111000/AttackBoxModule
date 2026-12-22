<?php
session_start();
if (empty($_SESSION['logged_in'])) { header('Location: login.php'); exit; }
$uploadMessage = '';
$messageClass = '';
if ($_SERVER['REQUEST_METHOD'] === 'POST' && isset($_FILES['image'])) {
    $allowed = ['2', '3'];
    $uploadOk = 1;
    $targetDir = __DIR__ . '/images/uploads/';
    $filename = basename($_FILES['image']['name']);
    $targetFile = $targetDir . $filename;
    $imageFileType = strtolower(pathinfo($targetFile, PATHINFO_EXTENSION));
    if ($_FILES['image']['error'] !== UPLOAD_ERR_OK) { $uploadMessage = 'The upload could not be completed.'; $uploadOk = 0; }
    if ($imageFileType != 'jpg' && $imageFileType != 'png' && $imageFileType != 'jpeg') { $uploadMessage = 'Sorry, only JPG, JPEG & PNG files are allowed.'; $uploadOk = 0; }
    if ($uploadOk === 1) {
        $check = exif_imagetype($_FILES['image']['tmp_name']);
        if (!in_array((string) $check, $allowed, true)) { $uploadMessage = 'What are you trying to do there?'; $uploadOk = 0; }
    }
    // The original content inspection is intentionally commented out.
    /*
    $image = file_get_contents($_FILES['image']['tmp_name']);
    if (strpos($image, "<?") !== FALSE) {
        $uploadMessage = 'Detected PHP content. PHP is not allowed!';
        $uploadOk = 0;
    }
    */
    if ($uploadOk === 1) {
        if (file_exists($targetFile)) { $uploadMessage = 'A file with that name is already in the archive.'; $uploadOk = 0; }
        elseif (move_uploaded_file($_FILES['image']['tmp_name'], $targetFile)) { $uploadMessage = 'Upload complete. Your photograph has been added to the archive.'; $messageClass = 'success'; }
        else { $uploadMessage = 'The photograph could not be saved.'; $uploadOk = 0; }
    }
    if ($uploadOk === 0 && $messageClass === '') { $messageClass = 'error'; }
}
$pageTitle = 'Magic — Add a photograph';
require __DIR__ . '/includes/header.php';
?>
<header class="major">
    <p class="eyebrow">MEMBERS AREA</p>
    <h1>Add a photograph</h1>
    <p>Choose an image to add it to the public collection.</p>
</header>
<section class="form-panel">
    <?php if ($uploadMessage !== ''): ?>
        <p class="notice <?= htmlspecialchars($messageClass, ENT_QUOTES, 'UTF-8') ?>" role="status"><?= htmlspecialchars($uploadMessage, ENT_QUOTES, 'UTF-8') ?></p>
    <?php endif; ?>
    <form action="upload.php" method="post" enctype="multipart/form-data">
        <div class="fields">
            <div class="field"><label for="image">Photograph</label><input type="file" name="image" id="image" accept=".jpg,.jpeg,.png" required /><p class="field-note">JPG, JPEG or PNG files.</p></div>
        </div>
        <ul class="actions">
            <li><button type="submit" class="primary">Upload image</button></li>
            <li><a href="index.php" class="button">View gallery</a></li>
            <li><a href="logout.php" class="button">Sign out</a></li>
        </ul>
    </form>
</section>
<?php require __DIR__ . '/includes/footer.php'; ?>
