<?php
require dirname(__DIR__, 2) . '/app/bootstrap.php';
lab_require_admin();
require APP_ROOT . '/ReportFormulaCalculator.php';

$email = isset($_GET['email']) && is_string($_GET['email']) ? trim($_GET['email']) : '';
$report = null;
$reportError = '';

$formula = 'revenue * 0.05';
$formulaRevenue = 12500.0;
$formulaResult = null;
$formulaError = '';
$formulaMode = 'legacy';

if ($_SERVER['REQUEST_METHOD'] === 'POST' && isset($_POST['formula'])) {
    $formula = isset($_POST['formula']) && is_string($_POST['formula']) ? $_POST['formula'] : '';
    $revenueInput = isset($_POST['revenue']) && is_string($_POST['revenue']) ? $_POST['revenue'] : '';
    $formulaMode = isset($_POST['formula_mode']) && is_string($_POST['formula_mode']) && $_POST['formula_mode'] === 'safe'
        ? 'safe'
        : 'legacy';

    if (!is_numeric($revenueInput) || !is_finite((float) $revenueInput)) {
        $formulaError = 'Enter a valid revenue amount.';
    } else {
        $formulaRevenue = (float) $revenueInput;
        try {
            $formulaResult = $formulaMode === 'safe'
                ? (new ReportFormulaCalculator())->evaluateSafe($formula, ['revenue' => $formulaRevenue])
                : ReportFormulaCalculator::evaluateLegacy($formula, ['revenue' => $formulaRevenue]);
        } catch (Throwable $exception) {
            error_log('Sales commission formula failed: ' . $exception->getMessage());
            $formulaError = 'The commission formula could not be evaluated.';
        }
    }
}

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
        <div class="card mt-3">
            <div class="card-header"><h3 class="card-title mb-0">Sales commission formula</h3></div>
            <div class="card-body">
                <p class="text-secondary">Finance staff can preview commission payout from a monthly revenue figure.</p>
                <?php if ($formulaError !== ''): ?>
                    <div class="alert alert-warning"><?= lab_e($formulaError) ?></div>
                <?php elseif ($formulaResult !== null): ?>
                    <div class="alert alert-success">Commission payout: <strong><?= lab_money($formulaResult) ?></strong></div>
                <?php endif; ?>
                <form method="post">
                    <div class="mb-3">
                        <label class="form-label" for="revenue">Revenue basis</label>
                        <input class="form-control" id="revenue" name="revenue" type="number" min="0" step="0.01" value="<?= lab_e((string) $formulaRevenue) ?>">
                    </div>
                    <div class="mb-3">
                        <label class="form-label" for="formula">Commission formula</label>
                        <input class="form-control font-monospace" id="formula" name="formula" value="<?= lab_e($formula) ?>">
                        <div class="form-hint">Available value: revenue. Example: revenue * 0.05</div>
                    </div>
                    <div class="d-flex flex-wrap gap-2">
                        <button class="btn btn-primary" type="submit" name="formula_mode" value="legacy">Legacy formula preview</button>
                        <button class="btn btn-outline-primary" type="submit" name="formula_mode" value="safe">Restricted parser preview</button>
                    </div>
                </form>
            </div>
        </div>
        <div class="mt-3">
            <a class="btn btn-outline-secondary" href="/admin/products.php">Back to catalog</a>
        </div>
    </div>
</div>
<?php lab_render_footer(); ?>
