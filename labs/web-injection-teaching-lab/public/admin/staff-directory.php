<?php
require dirname(__DIR__, 2) . '/app/bootstrap.php';
lab_require_admin();

$query = isset($_GET['q']) && is_string($_GET['q']) ? trim($_GET['q']) : '';
$document = new DOMDocument('1.0', 'UTF-8');
$documentLoaded = $document->load(LAB_DATA_DIR . '/documents/staff-directory.xml', LIBXML_NONET);
$matches = false;
$error = '';

if (!$documentLoaded) {
    $error = 'The staff directory could not be opened.';
} else {
    $xpath = new DOMXPath($document);

    if ($query === '') {
        $expression = '/directory/employee';
    } else {
        // Intentional teaching flaw: the search term is concatenated into XPath source.
        $expression = "/directory/employee[name = '" . $query . "']";
    }

    $matches = $xpath->query($expression);
    if ($matches === false) {
        $error = 'The directory search expression could not be evaluated.';
    }
}

lab_render_header('Staff Directory');
?>
<div class="row">
    <div class="col-lg-8">
        <div class="card">
            <div class="card-body">
                <p class="text-secondary">Search the internal staff directory for purchasing and order coordination contacts.</p>
                <form method="get" class="row g-2 align-items-end">
                    <div class="col-md-9">
                        <label class="form-label" for="q">Employee name</label>
                        <input class="form-control" id="q" name="q" value="<?= lab_e($query) ?>" placeholder="Search by name">
                    </div>
                    <div class="col-md-3">
                        <button class="btn btn-primary w-100" type="submit">Search directory</button>
                    </div>
                </form>
            </div>
        </div>
        <?php if ($error !== ''): ?>
            <div class="alert alert-warning mt-3"><?= lab_e($error) ?></div>
        <?php elseif ($matches !== false): ?>
            <div class="d-flex align-items-center justify-content-between mt-4 mb-2">
                <h3 class="h3 mb-0">Directory results</h3>
                <span class="text-secondary small"><?= (int) $matches->length ?> contacts</span>
            </div>
            <div class="card">
                <div class="table-responsive">
                    <table class="table table-vcenter card-table">
                        <thead><tr><th>Name</th><th>Department</th><th>Email</th></tr></thead>
                        <tbody>
                        <?php foreach ($matches as $employee): ?>
                            <tr>
                                <td><?= lab_e($employee->getElementsByTagName('name')->item(0)->textContent) ?></td>
                                <td><?= lab_e($employee->getElementsByTagName('department')->item(0)->textContent) ?></td>
                                <td><?= lab_e($employee->getElementsByTagName('email')->item(0)->textContent) ?></td>
                            </tr>
                        <?php endforeach; ?>
                        </tbody>
                    </table>
                </div>
            </div>
        <?php endif; ?>
    </div>
</div>
<?php lab_render_footer(); ?>
