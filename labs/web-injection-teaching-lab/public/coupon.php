<?php
require __DIR__ . '/../app/bootstrap.php';

$coupons = lab_read_json('coupons.json');
$legacyCoupon = $coupons['legacy'] ?? ['code' => 0, 'discount_percent' => 10, 'label' => 'Welcome discount'];
$message = '';
$applied = false;
$submittedCode = '';

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $submittedCode = isset($_POST['code']) && is_scalar($_POST['code']) ? trim((string) $_POST['code']) : '';

    // Intentional PHP 7.4 teaching flaw: the numeric legacy code is compared loosely.
    if ($submittedCode == $legacyCoupon['code']) {
        $applied = true;
        $message = $legacyCoupon['label'] . ' applied: ' . (int) $legacyCoupon['discount_percent'] . '% off.';
    } else {
        $standard = $coupons['standard'] ?? ['code' => 'NORTHSTAR10', 'discount_percent' => 10, 'label' => 'Northstar promotion'];
        if (hash_equals((string) $standard['code'], $submittedCode)) {
            $applied = true;
            $message = $standard['label'] . ' applied: ' . (int) $standard['discount_percent'] . '% off.';
        } else {
            $message = 'That promotion code could not be applied.';
        }
    }
}

lab_render_header('Promotions');
?>
<div class="row">
    <div class="col-lg-7">
        <div class="card">
            <div class="card-body">
                <h3 class="card-title">Apply a promotion</h3>
                <p class="text-secondary">Enter a promotion code to see whether it is available for your order.</p>
                <?php if ($message !== ''): ?>
                    <div class="alert <?= $applied ? 'alert-success' : 'alert-warning' ?>"><?= lab_e($message) ?></div>
                <?php endif; ?>
                <form method="post">
                    <label class="form-label" for="code">Promotion code</label>
                    <div class="input-group">
                        <input class="form-control" id="code" name="code" value="<?= lab_e($submittedCode) ?>" placeholder="Enter code">
                        <button class="btn btn-primary" type="submit">Apply code</button>
                    </div>
                </form>
            </div>
        </div>
    </div>
    <div class="col-lg-5">
        <div class="card">
            <div class="card-body">
                <h3 class="card-title">Promotion details</h3>
                <p class="text-secondary mb-0">Available promotions are checked when the code is submitted. Eligibility may depend on the current offer and order conditions.</p>
            </div>
        </div>
    </div>
</div>
<?php lab_render_footer(); ?>
