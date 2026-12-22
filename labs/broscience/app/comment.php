<?php
session_start();
if (!isset($_SESSION['id'])) {
    header('Location: /login.php');
    exit;
}
require_once __DIR__ . '/includes/db_connect.php';
$exercise_id = (int)($_POST['exercise_id'] ?? 0);
$comment = trim($_POST['comment'] ?? '');
if ($exercise_id > 0 && $comment !== '') {
    pg_query_params($db_conn, 'INSERT INTO comments (user_id, exercise_id, comment, is_private) VALUES ($1, $2, $3, FALSE)', [(int)$_SESSION['id'], $exercise_id, $comment]);
}
header('Location: /exercise.php?id=' . $exercise_id);
exit;
