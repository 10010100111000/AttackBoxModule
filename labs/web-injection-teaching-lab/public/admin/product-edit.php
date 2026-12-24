<?php
require dirname(__DIR__, 2) . '/app/bootstrap.php';
lab_require_admin();

$products = lab_products();
$id = isset($_GET['id']) ? (int) $_GET['id'] : 0;
$product = null;
foreach ($products as $item) {
    if ((int) $item['id'] === $id) {
        $product = $item;
        break;
    }
}

if ($id > 0 && $product === null) {
    http_response_code(404);
    lab_render_header('Product not found');
    echo '<div class="alert alert-warning">The requested catalog item was not found.</div>';
    lab_render_footer();
    exit;
}

if ($product === null) {
    $product = [
        'id' => 0,
        'name' => '',
        'sku' => '',
        'category' => 'Accessories',
        'price' => '0.00',
        'description' => '',
        'image' => '/catalog-media/assets/product-placeholder.svg',
        'original_image' => '',
        'legacy_preview' => ''
    ];
}

$isNewProduct = ((int) $product['id'] === 0);
$expectedVersion = (int) ($product['row_version'] ?? 0);
$error = '';
$notice = '';
$fileJournal = null;
$fileLockAcquired = false;
$recoveryFailed = false;

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $expectedVersion = isset($_POST['expected_version']) ? (int) $_POST['expected_version'] : 0;
    $product['name'] = isset($_POST['name']) && is_string($_POST['name']) ? trim($_POST['name']) : '';
    $product['sku'] = isset($_POST['sku']) && is_string($_POST['sku']) ? trim($_POST['sku']) : '';
    $product['category'] = isset($_POST['category']) && is_string($_POST['category']) ? trim($_POST['category']) : 'Accessories';
    $product['description'] = isset($_POST['description']) && is_string($_POST['description']) ? trim($_POST['description']) : '';
    $product['price'] = isset($_POST['price']) && is_scalar($_POST['price']) ? (float) $_POST['price'] : 0.0;

    if ($product['name'] === '' || $product['sku'] === '') {
        $error = 'Product name and SKU are required.';
    } elseif ($product['price'] < 0) {
        $error = 'Price must be zero or greater.';
    } else {
        if ((int) $product['id'] === 0) {
            try {
                $product['id'] = lab_allocate_product_id();
            } catch (Throwable $allocationError) {
                error_log('Product ID allocation failed: ' . $allocationError->getMessage());
                $error = 'A product ID could not be allocated.';
            }
        }

        if ($error === '') {
            $fileLockAcquired = lab_acquire_catalog_product_lock((int) $product['id']);
            if (!$fileLockAcquired) {
                $error = 'Another update for this product is in progress. Please retry.';
            } elseif (!lab_recover_catalog_file_operations_for_product((int) $product['id'])) {
                $recoveryFailed = true;
                $error = 'An earlier product update could not be safely recovered. Restart the lab before retrying.';
            }
        }

        if ($error === '' && isset($_FILES['image']) && $_FILES['image']['error'] !== UPLOAD_ERR_NO_FILE) {
            if ($_FILES['image']['error'] !== UPLOAD_ERR_OK) {
                $error = 'The image upload did not complete.';
            } else {
                $temporaryPath = $_FILES['image']['tmp_name'];
                $clientName = basename(str_replace('\\', '/', (string) $_FILES['image']['name']));
                $extension = strtolower(pathinfo($clientName, PATHINFO_EXTENSION));
                $imageInfo = @getimagesize($temporaryPath);
                $allowedExtensions = ['jpg', 'jpeg', 'png', 'gif'];
                $allowedMimeTypes = ['image/jpeg', 'image/png', 'image/gif'];

                if (!$imageInfo || !in_array($extension, $allowedExtensions, true) || !in_array($imageInfo['mime'], $allowedMimeTypes, true)) {
                    $error = 'Please upload a JPEG, PNG or GIF image.';
                } elseif ((int) $_FILES['image']['size'] > 5 * 1024 * 1024) {
                    $error = 'The image must be smaller than 5 MB.';
                } else {
                    $storedName = (int) $product['id'] . '-' . $clientName;
                    $sourcePath = LAB_UPLOAD_DIR . '/source/' . $storedName;
                    $previewPath = PUBLIC_ROOT . '/uploads/previews/' . $storedName;
                    $legacyPreviewName = (int) $product['id'] . '-supplier-label.preview';
                    $legacyPreviewPath = PUBLIC_ROOT . '/uploads/previews/' . $legacyPreviewName;
                    $thumbnailPath = PUBLIC_ROOT . '/uploads/thumbs/' . $storedName;
                    $fileJournal = lab_prepare_file_operation(
                        (int) $product['id'],
                        [$sourcePath, $previewPath, $legacyPreviewPath, $thumbnailPath]
                    );

                    if ($fileJournal === null) {
                        $error = 'The existing product image could not be protected for replacement.';
                    } elseif (!move_uploaded_file($temporaryPath, $sourcePath)) {
                        $error = 'The uploaded image could not be stored.';
                    } elseif (!copy($sourcePath, $previewPath) || !copy($sourcePath, $legacyPreviewPath)) {
                        $error = 'The original image preview could not be stored.';
                    } else {
                        $product['original_image'] = '/uploads/previews/' . rawurlencode($storedName);
                        $product['legacy_preview'] = '/uploads/previews/' . rawurlencode($legacyPreviewName);
                        $profilePath = APP_ROOT . '/private-media/catalog-media-profile.json';
                        $mediaProfile = json_decode((string) @file_get_contents($profilePath), true);
                        $thumbnailGeometry = is_array($mediaProfile) && isset($mediaProfile['thumbnail_geometry'])
                            ? (string) $mediaProfile['thumbnail_geometry']
                            : '640x480';
                        if (!preg_match('/^[0-9]{2,4}x[0-9]{2,4}$/D', $thumbnailGeometry)) {
                            $thumbnailGeometry = '640x480';
                        }

                        $command = '/usr/bin/convert -strip -thumbnail ' . escapeshellarg($thumbnailGeometry) . ' '
                            . escapeshellarg($sourcePath) . ' "' . $thumbnailPath . '" 2>&1';
                        $convertOutput = [];
                        $convertStatus = 1;
                        exec($command, $convertOutput, $convertStatus);

                        if ($convertStatus !== 0 || !is_file($thumbnailPath)) {
                            error_log('Image conversion failed: ' . implode("\n", $convertOutput));
                            $error = 'The product image could not be processed.';
                        } else {
                            $product['image'] = '/uploads/thumbs/' . rawurlencode($storedName);
                            $notice = 'Product image updated.';
                        }
                    }
                }
            }
        }

        if ($error !== '' && $fileJournal !== null) {
            if (!lab_recover_catalog_file_operation($fileJournal['operation_id'])) {
                $recoveryFailed = true;
                $error = 'The image update could not be safely restored. Restart the lab before retrying.';
            }
            $fileJournal = null;
        }

        if ($error === '') {
            $operationId = $fileJournal !== null ? $fileJournal['operation_id'] : null;
            $saveResult = lab_save_product($product, $isNewProduct, $expectedVersion, $operationId);
            if ($saveResult !== 'saved') {
                $rollbackSucceeded = $operationId === null
                    || lab_recover_catalog_file_operation($operationId);
                $fileJournal = null;
                if (!$rollbackSucceeded) {
                    $recoveryFailed = true;
                    $error = 'The image update could not be safely restored. Restart the lab before retrying.';
                } elseif ($saveResult === 'conflict') {
                    $error = 'This product changed after you opened the form. Reload it and apply your changes again.';
                } else {
                    $error = 'The catalog could not be saved.';
                }
            } else {
                if ($operationId !== null && !lab_finalize_file_operation($operationId)) {
                    error_log('Catalog save committed; file journal cleanup will retry during the next startup.');
                }
                if ($fileLockAcquired) {
                    if (!lab_release_catalog_product_lock((int) $product['id'])) {
                        error_log('Catalog product lock release failed after a successful image update.');
                    }
                    $fileLockAcquired = false;
                }
                header('Location: /admin/products.php');
                exit;
            }
        }
    }
    if ($fileLockAcquired) {
        if (!lab_release_catalog_product_lock((int) $product['id'])) {
            error_log('Catalog product lock release failed after an image update attempt.');
        }
        $fileLockAcquired = false;
    }
    if ($recoveryFailed) {
        http_response_code(503);
    }
}

lab_render_header($id > 0 ? 'Edit Product' : 'Add Product');
?>
<div class="row">
    <div class="col-lg-8">
        <div class="card">
            <div class="card-body">
                <?php if ($error !== ''): ?><div class="alert alert-danger"><?= lab_e($error) ?></div><?php endif; ?>
                <?php if ($notice !== ''): ?><div class="alert alert-success"><?= lab_e($notice) ?></div><?php endif; ?>
                <form method="post" enctype="multipart/form-data">
                    <input type="hidden" name="expected_version" value="<?= (int) $expectedVersion ?>">
                    <div class="row g-3">
                        <div class="col-md-8">
                            <label class="form-label" for="name">Product name</label>
                            <input class="form-control" id="name" name="name" value="<?= lab_e($product['name']) ?>" required>
                        </div>
                        <div class="col-md-4">
                            <label class="form-label" for="sku">SKU</label>
                            <input class="form-control" id="sku" name="sku" value="<?= lab_e($product['sku']) ?>" required>
                        </div>
                        <div class="col-md-6">
                            <label class="form-label" for="category">Category</label>
                            <select class="form-select" id="category" name="category">
                                <?php foreach (['Accessories', 'Storage', 'Networking', 'Security', 'Power'] as $category): ?>
                                    <option value="<?= lab_e($category) ?>" <?= $product['category'] === $category ? 'selected' : '' ?>><?= lab_e($category) ?></option>
                                <?php endforeach; ?>
                            </select>
                        </div>
                        <div class="col-md-6">
                            <label class="form-label" for="price">Unit price</label>
                            <input class="form-control" type="number" min="0" step="0.01" id="price" name="price" value="<?= lab_e($product['price']) ?>" required>
                        </div>
                        <div class="col-12">
                            <label class="form-label" for="description">Description</label>
                            <textarea class="form-control" id="description" name="description" rows="4"><?= lab_e($product['description']) ?></textarea>
                        </div>
                        <div class="col-12">
                            <label class="form-label" for="image">Product image</label>
                            <input class="form-control" type="file" id="image" name="image" accept="image/jpeg,image/png,image/gif">
                            <div class="form-hint">JPEG, PNG or GIF · maximum 5 MB. The storefront uses a resized copy.</div>
                        </div>
                    </div>
                    <div class="mt-4 d-flex gap-2">
                        <button class="btn btn-primary" type="submit">Save product</button>
                        <a class="btn btn-outline-secondary" href="/admin/products.php">Cancel</a>
                    </div>
                </form>
            </div>
        </div>
    </div>
    <div class="col-lg-4">
        <div class="card">
            <div class="card-body">
                <h3 class="card-title">Current image</h3>
                <img class="w-100 rounded border" src="<?= lab_e($product['image']) ?>" alt="<?= lab_e($product['name']) ?>">
                <?php if (!empty($product['original_image'])): ?>
                    <p class="mt-3 mb-2"><a href="<?= lab_e($product['original_image']) ?>" target="_blank" rel="noopener">Open original upload preview</a></p>
                <?php endif; ?>
                <?php if (!empty($product['legacy_preview'])): ?>
                    <form method="get" action="/cgi-bin/supplier-label-preview.cgi">
                        <input type="hidden" name="return_to" value="<?= lab_e($product['legacy_preview']) ?>">
                        <button class="btn btn-sm btn-outline-secondary" type="submit">Open through legacy supplier gateway</button>
                    </form>
                <?php endif; ?>
            </div>
        </div>
    </div>
</div>
<?php lab_render_footer(); ?>
