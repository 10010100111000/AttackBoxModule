<?php
declare(strict_types=1);
if (session_status() !== PHP_SESSION_ACTIVE) {
    session_name('PHPSESSID');
    session_start();
}
function isAuthenticated(): bool
{
    return isset($_SESSION['user_id'], $_SESSION['user_role']);
}
function currentUser(): array
{
    return [
        'user_id' => (int) ($_SESSION['user_id'] ?? 0),
        'username' => (string) ($_SESSION['username'] ?? ''),
        'full_name' => (string) ($_SESSION['full_name'] ?? ''),
        'user_role' => (string) ($_SESSION['user_role'] ?? ''),
    ];
}
function requireLogin(): array
{
    if (!isAuthenticated()) {
        header('Location: /login.php');
        exit;
    }
    return currentUser();
}
function requireRole(array $roles): array
{
    $user = requireLogin();
    if (!in_array($user['user_role'], $roles, true)) {
        http_response_code(403);
        exit('Access denied');
    }
    return $user;
}
function redirectToDashboard(): never
{
    $role = (string) ($_SESSION['user_role'] ?? 'student');
    if ($role === 'admin') header('Location: /admin/index.php');
    elseif ($role === 'lecturer') header('Location: /lecturer/index.php');
    else header('Location: /student/home.php');
    exit;
}
