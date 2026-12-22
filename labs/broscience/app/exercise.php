<?php
session_start();
require_once __DIR__ . '/includes/header.php';
require_once __DIR__ . '/includes/db_connect.php';
$theme = get_theme();
$id = isset($_GET['id']) ? (int)$_GET['id'] : 0;
$result = pg_query_params($db_conn, 'SELECT exercises.id, exercises.title, exercises.content, exercises.image, users.username, users.id AS author_id FROM exercises JOIN users ON exercises.author_id = users.id WHERE exercises.id = $1', [$id]);
$exercise = $result ? pg_fetch_assoc($result) : false;
?>
<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>BroScience : Exercise</title><link rel="stylesheet" href="/styles/<?php echo h($theme); ?>.css"></head>
<body class="<?php echo h(get_theme_class($theme)); ?>">
<?php include __DIR__ . '/includes/navbar.php'; ?>
<main class="panel">
<?php if (!$exercise): ?>
    <h1>Exercise not found</h1>
<?php else: ?>
    <p class="eyebrow">TRAINING ARTICLE</p><h1><?php echo h($exercise['title']); ?></h1>
    <p class="byline">By <a href="/user.php?id=<?php echo intval($exercise['author_id']); ?>"><?php echo h($exercise['username']); ?></a></p>
    <img class="article-image" src="/includes/img.php?path=<?php echo rawurlencode($exercise['image']); ?>" alt="">
    <div class="article-content"><?php echo h($exercise['content']); ?></div>
    <h2>Comments</h2>
    <?php
    $comments = pg_query_params($db_conn, 'SELECT comments.comment, comments.date_created, users.username FROM comments JOIN users ON comments.user_id = users.id WHERE comments.exercise_id = $1 AND comments.is_private = FALSE ORDER BY comments.id', [$id]);
    if ($comments) while ($comment = pg_fetch_assoc($comments)) {
        echo '<div class="comment"><strong>' . h($comment['username']) . '</strong><p>' . h($comment['comment']) . '</p></div>';
    }
    ?>
    <?php if (isset($_SESSION['id'])): ?>
        <form method="post" action="/comment.php"><input type="hidden" name="exercise_id" value="<?php echo intval($id); ?>"><label class="form-field">Add a comment<textarea name="comment" required rows="4"></textarea></label><button class="button">Post comment</button></form>
    <?php else: ?>
        <p><a href="/login.php">Log in</a> to leave a comment.</p>
    <?php endif; ?>
<?php endif; ?>
</main></body></html>
