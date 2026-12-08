<?php
function cleanup_invalid_subscribers(mysqli $db): void
{
    $db->query("DELETE FROM users WHERE email NOT REGEXP '^[^@[:space:]]+@[^@[:space:]]+[.][^@[:space:]]+$'");
}
