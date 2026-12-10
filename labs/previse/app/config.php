<?php
function connectDB() {
    $host = 'localhost';
    $user = 'root';
    $passwd = 'previse-training-db-2026';
    $db = 'previse';
    $connection = new mysqli($host, $user, $passwd, $db);
    if (!$connection->set_charset('utf8mb4')) {
        $connection->close();
        throw new RuntimeException('Unable to set MySQL connection charset to utf8mb4');
    }
    return $connection;
}
?>
