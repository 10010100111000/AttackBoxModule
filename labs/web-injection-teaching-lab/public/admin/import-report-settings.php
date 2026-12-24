<?php
require dirname(__DIR__, 2) . '/app/bootstrap.php';
require APP_ROOT . '/ReportExportJob.php';
lab_require_admin();

$example = new ReportExportJob();
$example->title = 'Quarterly order summary';
$example->format = 'text';
$serializedSettings = serialize($example);
$example->outputPath = '';
$example->content = '';

$error = '';
$imported = null;

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $serializedSettings = isset($_POST['settings']) && is_string($_POST['settings'])
        ? $_POST['settings']
        : '';

    if ($serializedSettings === '') {
        $error = 'The saved report settings are empty.';
    } else {
        // Intentional teaching flaw: legacy PHP objects are restored without an allowed_classes restriction.
        $job = @unserialize($serializedSettings);

        if ($job instanceof ReportExportJob) {
            $imported = [
                'title' => $job->title,
                'format' => $job->format,
                'output_path' => $job->outputPath,
                'content' => $job->content,
            ];
        } else {
            $error = 'The saved report settings could not be restored.';
        }
    }
}

lab_render_header('Import Report Settings');
?>
<div class="row">
    <div class="col-lg-8">
        <div class="card">
            <div class="card-header">
                <h3 class="card-title mb-0">Restore a saved report preset</h3>
            </div>
            <div class="card-body">
                <p class="text-secondary">Import a report preset exported by an older Northstar release to restore its title, output format and export settings.</p>
                <?php if ($error !== ''): ?>
                    <div class="alert alert-warning"><?= lab_e($error) ?></div>
                <?php endif; ?>
                <form method="post">
                    <label class="form-label" for="settings">Serialized report settings</label>
                    <textarea class="form-control font-monospace" id="settings" name="settings" rows="8"><?= lab_e($serializedSettings) ?></textarea>
                    <div class="mt-3">
                        <button class="btn btn-primary" type="submit">Import settings</button>
                    </div>
                </form>
            </div>
        </div>
        <?php if ($imported !== null): ?>
            <div class="card mt-3">
                <div class="card-header"><h3 class="card-title mb-0">Imported preset</h3></div>
                <div class="card-body">
                    <dl class="row mb-0">
                        <dt class="col-4">Title</dt>
                        <dd class="col-8"><?= lab_e($imported['title']) ?></dd>
                        <dt class="col-4">Format</dt>
                        <dd class="col-8"><?= lab_e($imported['format']) ?></dd>
                        <dt class="col-4">Output path</dt>
                        <dd class="col-8"><?= lab_e($imported['output_path']) ?></dd>
                    </dl>
                </div>
            </div>
        <?php endif; ?>
    </div>
</div>
<?php lab_render_footer(); ?>
