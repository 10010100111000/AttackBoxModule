<?php
session_start();
require_once __DIR__ . '/includes/header.php';
require_once __DIR__ . '/includes/db_connect.php';
$theme = get_theme();
$id = isset($_GET['id']) ? (int)$_GET['id'] : 0;
$result = pg_query_params($db_conn, 'SELECT id, username, email, date_created, is_admin FROM users WHERE id = $1', [$id]);
$user = $result ? pg_fetch_assoc($result) : false;
?>
<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>BroScience : User</title><link rel="stylesheet" href="/styles/<?php echo h($theme); ?>.css"></head>
<body class="<?php echo h(get_theme_class($theme)); ?>"><?php include __DIR__ . '/includes/navbar.php'; ?>
<main class="panel"><?php if (!$user): ?><h1>User not found</h1><?php else: ?><p class="eyebrow">COMMUNITY MEMBER</p><h1><?php echo h($user['username']); ?></h1><p>Email Address: <?php echo h($user['email']); ?></p><p>Member since <?php echo h($user['date_created']); ?></p><p>Total exercises posted: <?php
$count = pg_query_params($db_conn, 'SELECT COUNT(*) AS total FROM exercises WHERE author_id = $1', [$id]); echo h(pg_fetch_assoc($count)['total'] ?? '0');
?></p><p>Total comments posted: <?php $count = pg_query_params($db_conn, 'SELECT COUNT(*) AS total FROM comments WHERE user_id = $1 AND is_private = FALSE', [$id]); echo h(pg_fetch_assoc($count)['total'] ?? '0'); ?></p></main><?php endif; ?></body></html>
