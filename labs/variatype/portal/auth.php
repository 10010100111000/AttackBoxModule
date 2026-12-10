<?php
session_start();
$USERS = [
    'gitbot' => 'G1tB0t_Acc3ss_2025!'
];
function require_login() {
    if (!isset($_SESSION['user'])) {
        header('Location: /');
        exit();
    }
}
function logout() {
    session_destroy();
    header('Location: /');
    exit();
}
?>