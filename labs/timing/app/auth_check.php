<?php
// Session is valid for one hour.
ini_set('session.gc_maxlifetime', 3600);
session_set_cookie_params(3600);

session_start();

if (!isset($_SESSION['userid']) && strpos($_SERVER['REQUEST_URI'], "login.php") === false) {
    header('Location: ./login.php');
    die();
}
