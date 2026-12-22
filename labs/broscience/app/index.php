<?php
session_start();
include_once __DIR__ . '/includes/header.php';
include_once __DIR__ . '/includes/utils.php';
include_once __DIR__ . '/includes/db_connect.php';
$theme = get_theme();
?>
<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>BroScience : Home</title>
    <link rel="stylesheet" href="/styles/<?php echo htmlspecialchars($theme, ENT_QUOTES, 'UTF-8'); ?>.css">
</head>
<body class="<?php echo htmlspecialchars(get_theme_class($theme), ENT_QUOTES, 'UTF-8'); ?>">
<?php include_once __DIR__ . '/includes/navbar.php'; ?>
<main class="container">
    <section class="hero">
        <p class="eyebrow">TRAIN SMARTER</p>
        <h1>BroScience</h1>
        <p>Training notes, exercise ideas and advice from the community.</p>
    </section>
    <section class="section-heading"><h2>Latest exercises</h2><span>Community training journal</span></section>
    <div class="exercise-grid">
<?php
$res = pg_query($db_conn, 'SELECT exercises.id, username, title, image, SUBSTRING(content, 1, 150) AS excerpt, exercises.date_created, users.id AS author_id FROM exercises JOIN users ON author_id = users.id ORDER BY exercises.id');
if ($res && pg_num_rows($res) > 0) {
    while ($row = pg_fetch_assoc($res)) {
        $image = htmlspecialchars($row['image'], ENT_QUOTES, 'UTF-8');
        $title = htmlspecialchars($row['title'], ENT_QUOTES, 'UTF-8');
        $excerpt = htmlspecialchars($row['excerpt'], ENT_QUOTES, 'UTF-8');
        $author = htmlspecialchars($row['username'], ENT_QUOTES, 'UTF-8');
        echo '<article class="exercise-card"><a class="exercise-image" href="/exercise.php?id=' . intval($row['id']) . '"><img src="/includes/img.php?path=' . rawurlencode($image) . '" alt=""></a>';
        echo '<div class="card-body"><p class="eyebrow">TRAINING ARTICLE</p><h3><a href="/exercise.php?id=' . intval($row['id']) . '">' . $title . '</a></h3><p>' . $excerpt . '...</p><div class="byline">By <a href="/user.php?id=' . intval($row['author_id']) . '">' . $author . '</a></div></div></article>';
    }
} else {
    echo '<p>No exercises have been published yet.</p>';
}
?>
    </div>
</main>
<footer class="site-footer">BroScience · Train smart. Recover well.</footer>
</body>
</html>
