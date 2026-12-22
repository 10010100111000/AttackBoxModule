<?php
$staticPhotos = [
    ['file' => 'pic01.jpg', 'title' => 'Blue hour', 'description' => 'The city settles into the last light.', 'style' => 'style1'],
    ['file' => 'pic02.jpg', 'title' => 'After the rain', 'description' => 'A quieter view of familiar streets.', 'style' => 'style2'],
    ['file' => 'pic03.jpg', 'title' => 'Silent coast', 'description' => 'A long afternoon by the water.', 'style' => 'style3'],
    ['file' => 'pic04.jpg', 'title' => 'Night study', 'description' => 'Small lights against the dark.', 'style' => 'style4'],
    ['file' => 'pic05.jpg', 'title' => 'First light', 'description' => 'The archive, before the day begins.', 'style' => 'style5'],
    ['file' => 'pic06.jpg', 'title' => 'Long exposure', 'description' => 'Movement, held for a moment.', 'style' => 'style6'],
];
$uploadedPhotos = [];
foreach (glob(__DIR__ . '/images/uploads/*') as $path) {
    if (!is_file($path)) { continue; }
    $extension = strtolower(pathinfo($path, PATHINFO_EXTENSION));
    if (in_array($extension, ['jpg', 'jpeg', 'png'], true)) { $uploadedPhotos[] = basename($path); }
}
sort($uploadedPhotos);
$pageTitle = 'Magic — Image archive';
require __DIR__ . '/includes/header.php';
?>
<header class="major">
    <p class="eyebrow">PRIVATE COLLECTION / PUBLIC VIEW</p>
    <h1>Image archive</h1>
    <p>A collection of photographs, gathered one frame at a time.</p>
</header>
<section class="tiles" aria-label="Photograph collection">
    <?php foreach ($uploadedPhotos as $index => $filename): ?>
        <article class="style<?= (($index % 6) + 1) ?>">
            <span class="image"><img src="images/uploads/<?= rawurlencode($filename) ?>" alt="<?= htmlspecialchars($filename, ENT_QUOTES, 'UTF-8') ?>" /></span>
            <a href="images/uploads/<?= rawurlencode($filename) ?>">
                <h2><?= htmlspecialchars(pathinfo($filename, PATHINFO_FILENAME), ENT_QUOTES, 'UTF-8') ?></h2>
                <div class="content"><p>Recently added to the archive.</p></div>
            </a>
        </article>
    <?php endforeach; ?>
    <?php foreach ($staticPhotos as $photo): ?>
        <article class="<?= $photo['style'] ?>">
            <span class="image"><img src="assets/images/<?= $photo['file'] ?>" alt="<?= htmlspecialchars($photo['title'], ENT_QUOTES, 'UTF-8') ?>" /></span>
            <a href="assets/images/<?= $photo['file'] ?>">
                <h2><?= htmlspecialchars($photo['title'], ENT_QUOTES, 'UTF-8') ?></h2>
                <div class="content"><p><?= htmlspecialchars($photo['description'], ENT_QUOTES, 'UTF-8') ?></p></div>
            </a>
        </article>
    <?php endforeach; ?>
</section>
<?php require __DIR__ . '/includes/footer.php'; ?>
