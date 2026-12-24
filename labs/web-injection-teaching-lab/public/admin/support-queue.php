<?php
require dirname(__DIR__, 2) . '/app/bootstrap.php';
lab_require_admin();

$requests = lab_db('support_review')->query(
    "SELECT id, email, order_number, subject, message, status, created_at
     FROM support_requests
     ORDER BY id DESC"
)->fetchAll();

$linkedCustomers = [];
foreach ($requests as $request) {
    // Intentionally vulnerable second-order SQLi: the email was stored by the public form,
    // then concatenated into a new query when staff review the support queue.
    $sql = "SELECT id, display_name
            FROM customer_accounts
            WHERE email = '" . $request['email'] . "'
            ORDER BY id ASC
            LIMIT 1";
    $linkedCustomers[(int) $request['id']] = lab_db('support_review')->query($sql)->fetch();
}

lab_render_header('Customer support queue');
?>
<div class="d-flex justify-content-between align-items-center mb-3">
    <div>
        <h1 class="h2 mb-1">Customer support queue</h1>
        <p class="text-secondary mb-0"><?= count($requests) ?> requests awaiting review.</p>
    </div>
    <a class="btn btn-outline-secondary" href="/admin/products.php">Back to catalog</a>
</div>
<div class="row row-cards">
    <?php foreach ($requests as $request): ?>
        <?php $customer = $linkedCustomers[(int) $request['id']] ?? null; ?>
        <div class="col-12">
            <article class="card">
                <div class="card-body">
                    <div class="d-flex justify-content-between align-items-start gap-3">
                        <div>
                            <div class="text-secondary small">Request #<?= (int) $request['id'] ?> · <?= lab_e($request['created_at']) ?></div>
                            <h2 class="h3 mt-1 mb-2"><?= lab_e($request['subject']) ?></h2>
                        </div>
                        <span class="badge bg-yellow-lt"><?= lab_e($request['status']) ?></span>
                    </div>
                    <p class="mb-1">Email: <?= lab_e($request['email']) ?></p>
                    <p class="mb-1">Order: <?= lab_e($request['order_number'] ?: 'Not provided') ?></p>
                    <p class="mb-1"><?= $customer ? 'Linked customer: ' . lab_e($customer['display_name']) : 'Linked customer: No matching account' ?></p>
                    <p class="text-secondary mb-0"><?= nl2br(lab_e($request['message'])) ?></p>
                </div>
            </article>
        </div>
    <?php endforeach; ?>
</div>
<?php if (!$requests): ?>
    <div class="empty">
        <p class="empty-title">No support requests</p>
        <p class="empty-subtitle text-secondary">New customer requests will appear here.</p>
    </div>
<?php endif; ?>
<?php lab_render_footer(); ?>
