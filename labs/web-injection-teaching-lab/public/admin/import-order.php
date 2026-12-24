<?php
require dirname(__DIR__, 2) . '/app/bootstrap.php';
lab_require_admin();

$defaultXml = <<<'XML'
<?xml version="1.0" encoding="UTF-8"?>
<purchaseOrder>
    <orderNumber>PO-2026-1042</orderNumber>
    <supplier>Northstar Components</supplier>
    <items>
        <item>
            <sku>NS-DOCK-08</sku>
            <quantity>5</quantity>
            <unitPrice>89.00</unitPrice>
        </item>
    </items>
    <notes>Deliver to receiving desk before close of business.</notes>
</purchaseOrder>
XML;

$xml = $defaultXml;
$error = '';
$order = null;
$parserMode = 'legacy';

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $parserMode = isset($_POST['parser_mode']) && is_string($_POST['parser_mode']) && $_POST['parser_mode'] === 'safe'
        ? 'safe'
        : 'legacy';
    $xml = isset($_POST['xml']) && is_string($_POST['xml']) ? $_POST['xml'] : '';

    if (isset($_FILES['xml_file']) && $_FILES['xml_file']['error'] !== UPLOAD_ERR_NO_FILE) {
        if ($_FILES['xml_file']['error'] !== UPLOAD_ERR_OK) {
            $error = 'The XML upload did not complete.';
        } elseif ((int) $_FILES['xml_file']['size'] > 1024 * 1024) {
            $error = 'The XML file must be smaller than 1 MB.';
        } else {
            $uploadedXml = file_get_contents($_FILES['xml_file']['tmp_name']);
            if ($uploadedXml === false) {
                $error = 'The uploaded XML file could not be read.';
            } else {
                $xml = $uploadedXml;
            }
        }
    }

    if ($error === '' && $xml === '') {
        $error = 'The supplier order is empty.';
    }

    if ($error === '' && $parserMode === 'safe' && preg_match('/<!DOCTYPE\\b/i', $xml)) {
        $error = 'Restricted XML import does not accept document type declarations.';
        http_response_code(400);
    }

    if ($error === '') {
        $previousErrorMode = libxml_use_internal_errors(true);
        $document = new DOMDocument('1.0', 'UTF-8');
        if ($parserMode === 'safe') {
            // Safe comparison: do not load external subsets or substitute entities.
            $document->resolveExternals = false;
            $document->substituteEntities = false;
            $loaded = $document->loadXML($xml, LIBXML_NONET);
        } else {
            // Legacy importer intentionally resolves external entities for the XXE exercise.
            $document->resolveExternals = true;
            $document->substituteEntities = true;
            $loaded = $document->loadXML($xml, LIBXML_NOENT | LIBXML_DTDLOAD);
        }

        if (!$loaded) {
            $error = 'The supplier order could not be parsed. Check the XML structure.';
        } else {
            $xpath = new DOMXPath($document);
            $items = [];
            $itemNodes = $xpath->query('/purchaseOrder/items/item');

            if ($itemNodes !== false) {
                foreach ($itemNodes as $itemNode) {
                    $items[] = [
                        'sku' => (string) $xpath->evaluate('string(sku)', $itemNode),
                        'quantity' => (string) $xpath->evaluate('string(quantity)', $itemNode),
                        'unit_price' => (string) $xpath->evaluate('string(unitPrice)', $itemNode),
                    ];
                }
            }

            $order = [
                'number' => (string) $xpath->evaluate('string(/purchaseOrder/orderNumber)'),
                'supplier' => (string) $xpath->evaluate('string(/purchaseOrder/supplier)'),
                'notes' => (string) $xpath->evaluate('string(/purchaseOrder/notes)'),
                'items' => $items,
            ];
        }

        libxml_clear_errors();
        libxml_use_internal_errors($previousErrorMode);
    }
}

lab_render_header('Supplier Order Import');
?>
<div class="row g-4">
    <div class="col-lg-6">
        <div class="card">
            <div class="card-header">
                <h3 class="card-title mb-0">Supplier purchase order</h3>
            </div>
            <div class="card-body">
                <p class="text-secondary">Upload or paste the XML purchase order supplied with a delivery. The importer extracts the order reference, supplier, line items and notes.</p>
                <?php if ($error !== ''): ?>
                    <div class="alert alert-warning"><?= lab_e($error) ?></div>
                <?php endif; ?>
                <form method="post" enctype="multipart/form-data">
                    <div class="mb-3">
                        <label class="form-label" for="xml_file">XML file (optional)</label>
                        <input class="form-control" type="file" id="xml_file" name="xml_file" accept=".xml,application/xml,text/xml">
                        <div class="form-hint">Maximum 1 MB. If no file is selected, the XML text below is used.</div>
                    </div>
                    <label class="form-label" for="xml">Purchase order XML</label>
                    <textarea class="form-control font-monospace" id="xml" name="xml" rows="18"><?= lab_e($xml) ?></textarea>
                    <div class="mt-3 d-flex flex-wrap gap-2">
                        <button class="btn btn-primary" type="submit" name="parser_mode" value="legacy">Legacy XML import</button>
                        <button class="btn btn-outline-primary" type="submit" name="parser_mode" value="safe">Restricted XML import</button>
                    </div>
                    <p class="form-hint mt-2 mb-0">Legacy mode loads external DTDs and expands entities. Restricted mode disables external resolution and network access.</p>
                </form>
            </div>
        </div>
    </div>
    <div class="col-lg-6">
        <div class="card">
            <div class="card-header">
                <h3 class="card-title mb-0">Import result</h3>
            </div>
            <div class="card-body">
                <?php if ($order === null): ?>
                    <div class="empty">
                        <p class="empty-title">No order imported</p>
                        <p class="empty-subtitle text-secondary">Submit a supplier XML document to review its contents.</p>
                    </div>
                <?php else: ?>
                    <dl class="row">
                        <dt class="col-4">Order number</dt>
                        <dd class="col-8"><?= lab_e($order['number']) ?></dd>
                        <dt class="col-4">Supplier</dt>
                        <dd class="col-8"><?= lab_e($order['supplier']) ?></dd>
                    </dl>
                    <h4>Line items</h4>
                    <div class="table-responsive">
                        <table class="table table-sm">
                            <thead><tr><th>SKU</th><th>Quantity</th><th>Unit price</th></tr></thead>
                            <tbody>
                            <?php foreach ($order['items'] as $item): ?>
                                <tr>
                                    <td><?= lab_e($item['sku']) ?></td>
                                    <td><?= lab_e($item['quantity']) ?></td>
                                    <td><?= lab_e($item['unit_price']) ?></td>
                                </tr>
                            <?php endforeach; ?>
                            </tbody>
                        </table>
                    </div>
                    <h4>Supplier notes</h4>
                    <div class="border rounded p-3 bg-light"><?= nl2br(lab_e($order['notes'])) ?></div>
                <?php endif; ?>
            </div>
        </div>
    </div>
</div>
<?php lab_render_footer(); ?>
