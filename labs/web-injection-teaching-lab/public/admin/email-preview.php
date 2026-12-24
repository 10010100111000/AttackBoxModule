<?php
require dirname(__DIR__, 2) . '/app/bootstrap.php';
lab_require_admin();

$context = [
    'customer_name' => 'Taylor Reed',
    'order_reference' => 'NS-2026-0142',
    'delivery_date' => 'December 30, 2026',
    'support_email' => 'support@northstar.example',
];

$templateSource = (string) file_get_contents(APP_ROOT . '/views/email/order-confirmation.twig');
$preview = '';
$error = '';

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    foreach (['customer_name', 'order_reference', 'delivery_date', 'support_email'] as $field) {
        if (isset($_POST[$field]) && is_string($_POST[$field])) {
            $context[$field] = trim($_POST[$field]);
        }
    }

    if (isset($_POST['template_source']) && is_string($_POST['template_source'])) {
        $templateSource = $_POST['template_source'];
    }

    try {
        // Intentional teaching flaw: the editable email body is compiled as Twig source.
        $preview = lab_twig()->createTemplate($templateSource)->render($context);
    } catch (Throwable $exception) {
        error_log('Email template preview failed: ' . $exception->getMessage());
        http_response_code(400);
        $error = 'The email template could not be rendered.';
    }
} else {
    $preview = lab_twig()->render('order-confirmation.twig', $context);
}

lab_render_header('Email Template Preview');
?>
<div class="row g-4">
    <div class="col-lg-6">
        <div class="card">
            <div class="card-header">
                <h3 class="card-title mb-0">Message details</h3>
            </div>
            <div class="card-body">
                <form method="post">
                    <div class="mb-3">
                        <label class="form-label" for="customer_name">Customer name</label>
                        <input class="form-control" id="customer_name" name="customer_name" value="<?= lab_e($context['customer_name']) ?>">
                    </div>
                    <div class="mb-3">
                        <label class="form-label" for="order_reference">Order reference</label>
                        <input class="form-control" id="order_reference" name="order_reference" value="<?= lab_e($context['order_reference']) ?>">
                    </div>
                    <div class="mb-3">
                        <label class="form-label" for="delivery_date">Estimated delivery</label>
                        <input class="form-control" id="delivery_date" name="delivery_date" value="<?= lab_e($context['delivery_date']) ?>">
                    </div>
                    <div class="mb-3">
                        <label class="form-label" for="support_email">Support email</label>
                        <input class="form-control" id="support_email" name="support_email" value="<?= lab_e($context['support_email']) ?>">
                    </div>
                    <div class="mb-3">
                        <label class="form-label" for="template_source">Email body template</label>
                        <textarea class="form-control font-monospace" id="template_source" name="template_source" rows="12"><?= lab_e($templateSource) ?></textarea>
                        <div class="form-hint">Preview the message before sending it to a customer.</div>
                    </div>
                    <button class="btn btn-primary" type="submit">Preview email</button>
                </form>
            </div>
        </div>
    </div>
    <div class="col-lg-6">
        <div class="card">
            <div class="card-header">
                <h3 class="card-title mb-0">Rendered email preview</h3>
            </div>
            <div class="card-body email-preview">
                <?php if ($error !== ''): ?>
                    <div class="alert alert-danger"><?= lab_e($error) ?></div>
                <?php else: ?>
                    <?= $preview ?>
                <?php endif; ?>
            </div>
        </div>
    </div>
</div>
<?php lab_render_footer(); ?>
