<?php
require __DIR__ . '/../app/bootstrap.php';

$products = lab_products();
$query = isset($_GET['q']) && is_string($_GET['q']) ? trim($_GET['q']) : '';
$category = isset($_GET['category']) && is_string($_GET['category']) ? trim($_GET['category']) : '';
$sort = isset($_GET['sort']) && is_string($_GET['sort']) ? $_GET['sort'] : 'featured';

if ($query !== '') {
    $products = array_values(array_filter($products, function ($product) use ($query) {
        $haystack = ($product['name'] ?? '') . ' ' . ($product['sku'] ?? '') . ' ' . ($product['description'] ?? '');
        return stripos($haystack, $query) !== false;
    }));
}

if ($category !== '') {
    $products = array_values(array_filter($products, function ($product) use ($category) {
        return ($product['category'] ?? '') === $category;
    }));
}

if ($sort === 'price-low') {
    usort($products, function ($a, $b) {
        return (float) $a['price'] <=> (float) $b['price'];
    });
} elseif ($sort === 'price-high') {
    usort($products, function ($a, $b) {
        return (float) $b['price'] <=> (float) $a['price'];
    });
} elseif ($sort === 'name') {
    usort($products, function ($a, $b) {
        return strcmp((string) $a['name'], (string) $b['name']);
    });
}

$categories = [];
foreach (lab_products() as $product) {
    $categories[] = $product['category'];
}
$categories = array_values(array_unique($categories));

lab_render_header('Products');
?>
<div class="catalog-toolbar">
    <form class="row g-2 align-items-end" method="get">
        <div class="col-md-5">
            <label class="form-label" for="q">Search products</label>
            <input class="form-control" id="q" name="q" value="<?= lab_e($query) ?>" placeholder="Product name, SKU or description">
        </div>
        <div class="col-md-3">
            <label class="form-label" for="category">Category</label>
            <select class="form-select" id="category" name="category">
                <option value="">All categories</option>
                <?php foreach ($categories as $item): ?>
                    <option value="<?= lab_e($item) ?>" <?= $category === $item ? 'selected' : '' ?>><?= lab_e($item) ?></option>
                <?php endforeach; ?>
            </select>
        </div>
        <div class="col-md-2">
            <label class="form-label" for="sort">Sort by</label>
            <select class="form-select" id="sort" name="sort">
                <option value="featured" <?= $sort === 'featured' ? 'selected' : '' ?>>Featured</option>
                <option value="price-low" <?= $sort === 'price-low' ? 'selected' : '' ?>>Price: low to high</option>
                <option value="price-high" <?= $sort === 'price-high' ? 'selected' : '' ?>>Price: high to low</option>
                <option value="name" <?= $sort === 'name' ? 'selected' : '' ?>>Name</option>
            </select>
        </div>
        <div class="col-md-2">
            <button class="btn btn-primary w-100" type="submit">Apply</button>
        </div>
    </form>
</div>

<div class="d-flex align-items-center justify-content-between mb-3">
    <div class="text-secondary small"><?= count($products) ?> products</div>
    <a class="btn btn-outline-secondary btn-sm" href="/admin/products.php">Manage catalog</a>
</div>

<div class="row row-cards">
    <?php foreach ($products as $product): ?>
        <div class="col-sm-6 col-lg-4">
            <article class="card product-card h-100">
                <a class="product-image" href="/product.php?id=<?= (int) $product['id'] ?>">
                    <img src="<?= lab_e($product['image'] ?: '/assets/product-placeholder.svg') ?>" alt="<?= lab_e($product['name']) ?>">
                </a>
                <div class="card-body">
                    <div class="text-secondary small mb-1"><?= lab_e($product['category']) ?> · <?= lab_e($product['sku']) ?></div>
                    <h3 class="card-title"><a href="/product.php?id=<?= (int) $product['id'] ?>"><?= lab_e($product['name']) ?></a></h3>
                    <p class="text-secondary product-description"><?= lab_e($product['description']) ?></p>
                    <div class="d-flex align-items-center justify-content-between mt-3">
                        <strong class="h3 mb-0"><?= lab_money($product['price']) ?></strong>
                        <a class="btn btn-sm btn-outline-primary" href="/product.php?id=<?= (int) $product['id'] ?>">View details</a>
                    </div>
                </div>
            </article>
        </div>
    <?php endforeach; ?>
</div>

<?php if (!$products): ?>
    <div class="empty">
        <p class="empty-title">No matching products</p>
        <p class="empty-subtitle text-secondary">Try a different search term or category.</p>
        <a href="/" class="btn btn-primary">Clear filters</a>
    </div>
<?php endif; ?>
<?php lab_render_footer(); ?>
