<?php
require __DIR__ . '/../app/bootstrap.php';

$email = isset($_POST['email']) && is_string($_POST['email']) ? trim($_POST['email']) : '';
$orderNumber = isset($_POST['order_number']) && is_string($_POST['order_number']) ? trim($_POST['order_number']) : '';
$subject = isset($_POST['subject']) && is_string($_POST['subject']) ? trim($_POST['subject']) : '';
$message = isset($_POST['message']) && is_string($_POST['message']) ? trim($_POST['message']) : '';
$error = '';

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    if ($email === '' || $subject === '' || $message === '') {
        $error = 'Email, subject and message are required.';
    } else {
        // The untrusted email is stored safely. The second-order flaw is in the later staff lookup.
        $statement = lab_db('support_submit')->prepare(
            'INSERT INTO support_requests (email, order_number, subject, message)
             VALUES (:email, :order_number, :subject, :message)'
        );
        $statement->execute([
            ':email' => $email,
            ':order_number' => $orderNumber,
            ':subject' => $subject,
            ':message' => $message,
        ]);
        header('Location: /support.php?submitted=1', true, 302);
        exit;
    }
}

$submitted = isset($_GET['submitted']);
lab_render_header('Contact support');
?>
<div class="row justify-content-center">
    <div class="col-md-8 col-lg-7">
        <div class="card">
            <div class="card-body">
                <h1 class="h2 mb-2">Contact customer support</h1>
                <p class="text-secondary">Send our team a question about an order or product.</p>
                <?php if ($submitted): ?>
                    <div class="alert alert-success">Your request has been received. Our team will review it shortly.</div>
                <?php endif; ?>
                <?php if ($error !== ''): ?>
                    <div class="alert alert-warning"><?= lab_e($error) ?></div>
                <?php endif; ?>
                <form method="post">
                    <div class="mb-3">
                        <label class="form-label" for="email">Email address</label>
                        <input class="form-control" id="email" name="email" type="text" inputmode="email" autocomplete="email" value="<?= lab_e($email) ?>" required>
                    </div>
                    <div class="mb-3">
                        <label class="form-label" for="order_number">Order number (optional)</label>
                        <input class="form-control" id="order_number" name="order_number" value="<?= lab_e($orderNumber) ?>">
                    </div>
                    <div class="mb-3">
                        <label class="form-label" for="subject">Subject</label>
                        <input class="form-control" id="subject" name="subject" value="<?= lab_e($subject) ?>" required>
                    </div>
                    <div class="mb-3">
                        <label class="form-label" for="message">How can we help?</label>
                        <textarea class="form-control" id="message" name="message" rows="4" required><?= lab_e($message) ?></textarea>
                    </div>
                    <button class="btn btn-primary" type="submit">Send request</button>
                </form>
            </div>
        </div>
    </div>
</div>
<?php lab_render_footer(); ?>
