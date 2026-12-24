<?php
require __DIR__ . '/../app/bootstrap.php';

$requestedFile = isset($_GET['file']) && is_string($_GET['file']) ? $_GET['file'] : 'shipping-policy.txt';
$documentPath = LAB_DATA_DIR . '/documents/' . $requestedFile;
$document = @file_get_contents($documentPath);

lab_render_header('Document Library');
?>
<div class="row">
    <div class="col-lg-4">
        <div class="list-group">
            <a class="list-group-item list-group-item-action" href="/documents.php?file=shipping-policy.txt">Shipping policy</a>
            <a class="list-group-item list-group-item-action" href="/documents.php?file=warranty.txt">Warranty information</a>
        </div>
    </div>
    <div class="col-lg-8">
        <div class="card">
            <div class="card-header"><h3 class="card-title mb-0">Document preview</h3></div>
            <div class="card-body">
                <?php if ($document === false): ?>
                    <div class="alert alert-warning">The requested document could not be opened.</div>
                <?php else: ?>
                    <div class="text-secondary small mb-2"><?= lab_e($requestedFile) ?></div>
                    <pre class="document-preview"><?= lab_e($document) ?></pre>
                <?php endif; ?>
            </div>
        </div>
    </div>
</div>
<?php lab_render_footer(); ?>
