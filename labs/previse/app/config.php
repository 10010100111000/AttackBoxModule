<?php
function connectDB() {
    $host = 'localhost';
    $user = 'root';
    $passwd = 'previse-training-db-2026';
    $db = 'previse';
    return new mysqli($host, $user, $passwd, $db);
}
?>
