<?php
if (session_status() === PHP_SESSION_NONE) {
    session_start();
}
if (!isset($_SESSION['userid']) || (int)($_SESSION['role'] ?? 0) !== 1) {
    header('Location: ./index.php');
    die();
}
