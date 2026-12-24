<?php
require dirname(__DIR__, 2) . '/app/bootstrap.php';
lab_require_admin();

$email = isset($_GET['email']) && is_string($_GET['email']) ? trim($_GET['email']) : '';
$report = null;
$reportError = '';

if (isset($_GET['email'])) {
    // Intentionally vulnerable: the customer email is concatenated into the monthly aggregate query.
    // The legacy report also renders PDO diagnostics, creating an error-based SQLi response channel.
    // The page returns only aggregate values on successful queries, not matching order rows.
    $sql = "SELECT COUNT(*) AS order_count, COALESCE(SUM(o.total), 0) AS revenue
            FROM orders o
            INNER JOIN customer_accounts c ON c.id = o.customer_id
            WHERE o.placed_at >= '2026-12-01'
              AND o.placed_at < '2027-01-01'
              AND (c.email = '" . $email . "')";
    try {
        $report = lab_db('sales_report')->query($sql)->fetch();
    } catch (PDOException $error) {
        error_log('Sales report query failed: ' . $error->getMessage());
        // Intentionally vulnerable legacy diagnostic: the database exception is rendered to the admin.
        $reportError = $error->getMessage();
    }
}

lab_render_header('Monthly sales report');
?>
<div class="row">
    <div class="col-lg-8">
        <div class="card">
            <div class="card-body">
                <h1 class="h2 mb-2">December 2026 sales report</h1>
                <p class="text-secondary">Review monthly order totals for a customer account.</p>
                <form method="get" class="row g-2 align-items-end">
                    <div class="col-md-8">
                        <label class="form-label" for="email">Customer email</label>
                        <input class="form-control" id="email" name="email" value="<?= lab_e($email) ?>" placeholder="name@example.test">
                    </div>
                    <div class="col-md-4">
                        <button class="btn btn-primary w-100" type="submit">Generate report</button>
                    </div>
                </form>
            </div>
        </div>
        <?php if ($reportError !== ''): ?>
            <div class="alert alert-warning mt-3">
                <p class="mb-1">The report could not be generated. Database diagnostic:</p>
                <code><?= lab_e($reportError) ?></code>
            </div>
        <?php elseif ($report !== null): ?>
            <div class="row row-cards mt-2">
                <div class="col-sm-6">
                    <div class="card">
                        <div class="card-body">
                            <div class="subheader">Matching orders</div>
                            <div class="h1 mb-0"><?= (int) $report['order_count'] ?> orders matched</div>
                        </div>
                    </div>
                </div>
                <div class="col-sm-6">
                    <div class="card">
                        <div class="card-body">
                            <div class="subheader">Reported revenue</div>
                            <div class="h1 mb-0"><?= lab_money($report['revenue']) ?></div>
                        </div>
                    </div>
                </div>
            </div>
            <p class="text-secondary small mt-3">This report displays aggregate values only. Individual order records are not shown.</p>
        <?php endif; ?>
        <div class="mt-3">
            <a class="btn btn-outline-secondary" href="/admin/products.php">Back to catalog</a>
        </div>
    </div>
</div>
<?php lab_render_footer(); ?>
