<?php
if (isset($_GET['img'])) {
    $img = $_GET['img'];
    if (strpos($img, '../') !== false || strpos($img, '/') === 0 || strpos($img, 'file://') !== false) {
        echo "Hacking attempt detected!";
        exit;
    }
    include($img);
}
