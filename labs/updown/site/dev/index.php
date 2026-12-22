<?php
chdir(__DIR__);
define("DIRECTACCESS", false);
$page = isset($_GET['page']) ? $_GET['page'] : '';

if ($page && !preg_match("/bin|usr|home|var|etc/i", $page)) {
    include($_GET['page'] . ".php");
} else {
    include("checker.php");
}
?>
