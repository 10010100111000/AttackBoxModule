<?php
session_start();
$USERS = require '/etc/variatype/portal-users.php';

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
