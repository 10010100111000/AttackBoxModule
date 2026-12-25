<?php
session_start();
include("admin/db.php");

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    if (isset($_POST['username'])) {
        try {
            $pdo->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);

            $username = $_POST['username'];
            $query = "SELECT * FROM users WHERE username = '$username'";
            $result = $pdo->query($query);
            $user = $result->fetch(PDO::FETCH_ASSOC);

            /* Implement mailer logic to send password */
            if ($user) {
                $_SESSION['displayMessage'] = "Successfully sent password reset request!";
                header('Location: /forgot_password.php');
                exit;
            }

            $_SESSION['errorMessage'] = "Unable to process request, try again!";
            header('Location: /forgot_password.php');
            exit;
        } catch (PDOException $e) {
            $_SESSION['errorMessage'] = 'Connection failed: ' . $e->getMessage();
            header('Location: /forgot_password.php');
            exit;
        }
    }

    header('Location: /login.php');
    exit;
}
?>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta http-equiv="X-UA-Compatible" content="IE=edge">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>MonitorsThree - Password Reset</title>
    <link rel="stylesheet" href="/assets/site.css">
</head>
<body>
<div class="page-container login-container">
    <main class="page-content">
        <div class="content-wrapper">
            <section class="content">
                <form action="#" method="POST">
                    <div class="panel panel-body login-form">
                        <div class="text-center">
                            <div class="brand-mark">MONITORS<span>THREE</span></div>
                            <h1 class="content-group">Password recovery</h1>
                            <p class="display-block">We'll send you instructions in email</p>
                        </div>
                        <div class="form-group has-feedback">
                            <input type="text" name="username" class="form-control" placeholder="Your username">
                        </div>
                        <?php
                        if (isset($_SESSION['errorMessage'])) {
                            echo "<div class='alert alert-danger'>" . $_SESSION['errorMessage'] . "</div>";
                            unset($_SESSION['errorMessage']);
                        } elseif (isset($_SESSION['displayMessage'])) {
                            echo "<div class='alert alert-success'>" . $_SESSION['displayMessage'] . "</div>";
                            unset($_SESSION['displayMessage']);
                        }
                        ?>
                        <button type="submit" class="button btn-block">Reset password</button>
                        <a class="back-link" href="/login.php">Back to sign in</a>
                    </div>
                </form>
                <footer class="footer text-muted">
                    Copyright &copy; 2024. <a href="/">MonitorsThree</a>
                </footer>
            </section>
        </div>
    </main>
</div>
</body>
</html>
