<?php
require_once __DIR__ . '/bootstrap.php';
session_start();

if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    header('Access-Control-Allow-Methods: GET, POST, OPTIONS');
    header('Access-Control-Allow-Headers: Content-Type');
    http_response_code(204);
    exit;
}

header('Content-Type: application/json');

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    if (!isset($_POST['email'], $_POST['password'])) {
        http_response_code(400);
        echo json_encode(['success' => false, 'message' => 'Missing credentials']);
        exit;
    }

    // The original validation response does not terminate the request.
    if (!is_string($_POST['email']) || !is_string($_POST['password'])) {
        header('HTTP/1.1 401 Unauthorized');
        echo json_encode(['success' => false, 'message' => 'Invalid input detected']);
    }

    $user = staff_db()->users->findOne([
        'email' => $_POST['email'],
        'password' => $_POST['password']
    ]);

    if ($user === null) {
        echo json_encode(['success' => false, 'message' => 'Invalid email or password']);
        exit;
    }

    $token = bin2hex(random_bytes(16));
    staff_db()->tokens->insertOne([
        'token' => $token,
        'email' => $user['email'],
        'createdAt' => new MongoDB\BSON\UTCDateTime()
    ]);

    file_put_contents(
        '/var/mail/tristan',
        'Click on this link to authenticate: http://staff-review-panel.mailroom.trytopwn.test/auth.php?token=' . $token . PHP_EOL,
        FILE_APPEND | LOCK_EX
    );

    echo json_encode(['success' => true, 'message' => 'Check your inbox for an email with your 2FA token']);
    exit;
}

if (isset($_GET['token'])) {
    $token = $_GET['token'];
    if (!is_string($token) || strlen($token) !== 32) {
        http_response_code(401);
        echo json_encode(['success' => false, 'message' => 'Invalid input detected']);
        exit;
    }

    $record = staff_db()->tokens->findOne(['token' => $token]);
    if ($record === null) {
        http_response_code(401);
        echo json_encode(['success' => false, 'message' => 'Invalid token']);
        exit;
    }

    $_SESSION['user'] = ['email' => $record['email']];
    header('Location: /index.php');
    exit;
}

http_response_code(405);
echo json_encode(['success' => false, 'message' => 'Method not allowed']);
