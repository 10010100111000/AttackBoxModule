<?php
require __DIR__ . '/../app/bootstrap.php';

if ($_SERVER['REQUEST_METHOD'] === 'POST' && isset($_POST['sql_lesson_choice']) && is_string($_POST['sql_lesson_choice'])) {
    $lessonChoice = $_POST['sql_lesson_choice'];
    if ($lessonChoice === 'start' || $lessonChoice === 'skip') {
        $_SESSION['sql_lesson_intro_seen'] = true;
        $destination = $lessonChoice === 'start' ? '/sql-playground.php' : '/';
        header('Location: ' . $destination, true, 303);
        exit;
    }
}

$showSqlLessonIntro = empty($_SESSION['sql_lesson_intro_seen']);

$query = isset($_GET['q']) && is_string($_GET['q']) ? trim($_GET['q']) : '';
$category = isset($_GET['category']) && is_string($_GET['category']) ? trim($_GET['category']) : '';
$sort = isset($_GET['sort']) && is_string($_GET['sort']) ? $_GET['sort'] : 'id';
$sortMode = isset($_GET['sort_mode']) && is_string($_GET['sort_mode']) && $_GET['sort_mode'] === 'safe'
    ? 'safe'
    : 'legacy';

$sql = 'SELECT id, name, sku, category, price, description, image
        FROM products
        WHERE 1 = 1';

if ($query !== '') {
    // Intentionally vulnerable: search text is inserted into a LIKE expression.
    $sql .= " AND (name LIKE '%" . $query . "%' OR sku LIKE '%" . $query . "%' OR description LIKE '%" . $query . "%')";
}

if ($category !== '') {
    // Intentionally vulnerable: category is concatenated into a quoted SQL value.
    $sql .= " AND category = '" . $category . "'";
}

if ($sortMode === 'safe') {
    // Secure comparison: SQL identifiers and directions cannot be bound as values,
    // so map the request to a fixed set of complete ORDER BY expressions.
    $safeSorts = [
        'id' => 'id',
        'featured' => 'id',
        'price ASC' => 'price ASC',
        'price DESC' => 'price DESC',
        'name' => 'name',
    ];
    $sortExpression = $safeSorts[$sort] ?? 'id';
} else {
    // Intentionally vulnerable: the selected sort expression is inserted as SQL.
    $sortExpression = $sort === 'featured' ? 'id' : $sort;
}
$sql .= ' ORDER BY ' . $sortExpression;

$products = lab_db('catalog_read')->query($sql)->fetchAll();
$categories = lab_db('catalog_read')->query('SELECT DISTINCT category FROM products ORDER BY category')->fetchAll(PDO::FETCH_COLUMN);

lab_render_header('Products');
?>
<?php if ($showSqlLessonIntro): ?>
    <div class="sql-intro-backdrop">
        <section class="sql-intro-dialog" role="dialog" aria-modal="true" aria-labelledby="sql-intro-title" aria-describedby="sql-intro-description">
            <div class="sql-intro-kicker">NORTHSTAR TRAINING · FIRST VISIT</div>
            <h2 id="sql-intro-title">Would you like a guided SQL injection lesson?</h2>
            <p id="sql-intro-description">Try a short, self-contained login scenario. You can inspect the request, see the SQL the server runs, and compare the result.</p>
            <div class="sql-intro-actions">
                <form method="post" action="/">
                    <button class="btn btn-primary" type="submit" name="sql_lesson_choice" value="start">Start the lesson</button>
                </form>
                <form method="post" action="/">
                    <button class="btn btn-outline-secondary" type="submit" name="sql_lesson_choice" value="skip">Skip for now</button>
                </form>
            </div>
            <div class="sql-intro-footnote">Skipping keeps you on the product catalog. You can open the lesson later from this page.</div>
        </section>
    </div>
<?php endif; ?>
<div class="d-flex gap-2 mb-3">
    <a class="btn btn-outline-primary btn-sm" href="/sql-playground.php">SQL injection lab</a>
    <a class="btn btn-outline-secondary btn-sm" href="/track-order.php">Track an order</a>
    <a class="btn btn-outline-secondary btn-sm" href="/account/login.php">Customer sign in</a>
    <a class="btn btn-outline-secondary btn-sm" href="/support.php">Contact support</a>
</div>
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
                <option value="id" <?= $sort === 'id' ? 'selected' : '' ?>>Featured</option>
                <option value="price ASC" <?= $sort === 'price ASC' ? 'selected' : '' ?>>Price: low to high</option>
                <option value="price DESC" <?= $sort === 'price DESC' ? 'selected' : '' ?>>Price: high to low</option>
                <option value="name" <?= $sort === 'name' ? 'selected' : '' ?>>Name</option>
            </select>
            <label class="form-label mt-2" for="sort_mode">Sort handling</label>
            <select class="form-select" id="sort_mode" name="sort_mode">
                <option value="legacy" <?= $sortMode === 'legacy' ? 'selected' : '' ?>>Legacy</option>
                <option value="safe" <?= $sortMode === 'safe' ? 'selected' : '' ?>>Validated</option>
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
