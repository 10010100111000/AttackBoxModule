<?php
declare(strict_types=1);
if (session_status() !== PHP_SESSION_ACTIVE) {
    session_name('gavel_session');
    session_set_cookie_params(['httponly'=>true,'samesite'=>'Strict','path'=>'/']);
    session_start();
}
