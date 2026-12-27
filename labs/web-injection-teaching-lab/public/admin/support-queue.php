<?php
require dirname(__DIR__, 2) . '/app/bootstrap.php';
lab_require_admin();

if (!isset($_SESSION['support_queue_csrf'])) {
    $_SESSION['support_queue_csrf'] = bin2hex(random_bytes(32));
}
$csrfToken = (string) $_SESSION['support_queue_csrf'];

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $postedToken = isset($_POST['csrf_token']) && is_string($_POST['csrf_token']) ? $_POST['csrf_token'] : '';
    if (!hash_equals($csrfToken, $postedToken)) {
        http_response_code(403);
        exit('Invalid request token.');
    }

    $requestId = isset($_POST['request_id']) && is_scalar($_POST['request_id'])
        ? (int) $_POST['request_id']
        : 0;
    if ($requestId < 1) {
        http_response_code(400);
        exit('Invalid support request.');
    }

    // The action account can read only id/status and update only status.
    $resolve = lab_db('support_resolve')->prepare(
        "UPDATE support_requests
         SET status = 'closed'
         WHERE id = :id AND status = 'open'"
    );
    $resolve->execute([':id' => $requestId]);
    header('Location: /admin/support-queue.php?updated=' . ($resolve->rowCount() === 1 ? '1' : '0'), true, 302);
    exit;
}

$notice = '';
if (isset($_GET['updated']) && $_GET['updated'] === '1') {
    $notice = 'Request closed.';
} elseif (isset($_GET['updated']) && $_GET['updated'] === '0') {
    $notice = 'Request was already closed or was not found.';
}

$requests = lab_db('support_review')->query(
    "SELECT id, email, order_number, subject, message, status, created_at
     FROM support_requests
     ORDER BY id DESC"
)->fetchAll();

if (isset($_GET['download']) && $_GET['download'] === 'csv') {
    header('Content-Type: text/csv; charset=UTF-8');
    header('Content-Disposition: attachment; filename="support-requests.csv"');
    header('Cache-Control: no-store');
    $output = fopen('php://output', 'wb');
    fputcsv($output, ['Request', 'Received', 'Email', 'Order', 'Subject', 'Message', 'Status']);
    foreach ($requests as $request) {
        // The legacy export quotes CSV fields but does not neutralize spreadsheet formulas.
        fputcsv($output, [
            $request['id'],
            $request['created_at'],
            $request['email'],
            $request['order_number'],
            $request['subject'],
            $request['message'],
            $request['status'],
        ]);
    }
    fclose($output);
    exit;
}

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
        <p class="text-secondary mb-0"><?= count($requests) ?> requests.</p>
    </div>
    <div class="d-flex gap-2">
        <a class="btn btn-outline-primary" href="/admin/support-queue.php?download=csv">Download request report</a>
        <a class="btn btn-outline-secondary" href="/admin/products.php">Back to catalog</a>
    </div>
</div>
<?php if ($notice !== ''): ?>
    <div class="alert alert-success"><?= lab_e($notice) ?></div>
<?php endif; ?>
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
                        <span class="badge <?= $request['status'] === 'closed' ? 'bg-secondary-lt' : 'bg-yellow-lt' ?>"><?= lab_e($request['status']) ?></span>
                    </div>
                    <p class="mb-1">Email: <?= lab_e($request['email']) ?></p>
                    <p class="mb-1">Order: <?= lab_e($request['order_number'] ?: 'Not provided') ?></p>
                    <p class="mb-1"><?= $customer ? 'Linked customer: ' . lab_e($customer['display_name']) : 'Linked customer: No matching account' ?></p>
                    <?php // Legacy ticket renderer trusts stored customer-provided HTML; staff browser interprets it. ?>
                    <div class="text-secondary mb-0"><?= nl2br($request['message']) ?></div>
                    <?php if ($request['status'] === 'open'): ?>
                        <form method="post" class="mt-3">
                            <input type="hidden" name="csrf_token" value="<?= lab_e($csrfToken) ?>">
                            <input type="hidden" name="request_id" value="<?= (int) $request['id'] ?>">
                            <button class="btn btn-sm btn-outline-primary" type="submit">Mark as closed</button>
                        </form>
                    <?php endif; ?>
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
