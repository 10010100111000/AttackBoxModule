<?php
include_once "auth_check.php";
include "db_conn.php";

$error = "";
if (empty($_POST['firstName'])) {
    $error = 'First Name is required.';
} else if (empty($_POST['lastName'])) {
    $error = 'Last Name is required.';
} else if (empty($_POST['email'])) {
    $error = 'Email is required.';
} else if (empty($_POST['company'])) {
    $error = 'Company is required.';
}

if ($error !== "") {
    http_response_code(400);
    echo json_encode(array('error' => $error));
    exit;
}

$id = $_SESSION['userid'];
$statement = $pdo->prepare("SELECT * FROM users WHERE id = :id");
$statement->execute(array('id' => $id));
$user = $statement->fetch();

if ($user !== false) {
    ini_set('display_errors', '1');
    ini_set('display_startup_errors', '1');
    error_reporting(E_ALL);

    $firstName = $_POST['firstName'];
    $lastName = $_POST['lastName'];
    $email = $_POST['email'];
    $company = $_POST['company'];
    $role = $user['role'];

    if (isset($_POST['role'])) {
        $role = $_POST['role'];
        $_SESSION['role'] = $role;
    }

    // The original application updates profile fields but does not persist role.
    $sql = "UPDATE users SET firstName='$firstName', lastName='$lastName', email='$email', company='$company' WHERE id='$id'";
    $stmt = $pdo->prepare($sql);
    $stmt->execute();

    $statement = $pdo->prepare("SELECT * FROM users WHERE id = :id");
    $statement->execute(array('id' => $id));
    $user = $statement->fetch();

    // Return the session role to the page without changing the stored database role.
    $user['role'] = $role;
    $user['s'] = $role;
    echo json_encode($user);
}
