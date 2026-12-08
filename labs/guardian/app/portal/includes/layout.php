<?php
declare(strict_types=1);
function e(mixed $value): string
{
    return htmlspecialchars((string) $value, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
}
function renderHeader(string $title): void
{
    $user = function_exists('currentUser') && isAuthenticated() ? currentUser() : null;
    echo '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">';
    echo '<title>' . e($title) . ' - Guardian University</title><link rel="stylesheet" href="/static/styles/guardian.css"></head><body>';
    echo '<header class="topbar"><a class="brand" href="/">GUARDIAN UNIVERSITY</a><nav>';
    if ($user) {
        if ($user['user_role'] === 'student') echo '<a href="/student/home.php">Dashboard</a><a href="/student/assignments.php">Assignments</a><a href="/student/chat.php">Messages</a>';
        elseif ($user['user_role'] === 'lecturer') echo '<a href="/lecturer/index.php">Lecturer Home</a><a href="/lecturer/submissions.php">Submissions</a><a href="/lecturer/notices/create.php">Notices</a>';
        else echo '<a href="/admin/index.php">Administration</a><a href="/admin/users.php">Users</a><a href="/admin/notices.php">Notice Review</a><a href="/admin/reports.php">Reports</a>';
        echo '<span class="user">' . e($user['full_name']) . ' · ' . e($user['user_role']) . '</span><a href="/logout.php">Sign out</a>';
    } else echo '<a href="/login.php">Student Portal</a><a href="/help.php">Help</a>';
    echo '</nav></header><main class="container">';
}
function renderFooter(): void
{
    echo '</main><footer class="footer">Guardian University · Student and Academic Services</footer></body></html>';
}
function notice(string $message, string $kind = 'info'): void
{
    echo '<div class="notice ' . e($kind) . '">' . e($message) . '</div>';
}
