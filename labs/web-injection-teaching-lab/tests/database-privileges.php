<?php
declare(strict_types=1);

require '/var/www/html/app/database.php';

function expect_denied(PDO $connection, string $sql, string $label): void
{
    try {
        $connection->query($sql)->fetchAll();
    } catch (PDOException $error) {
        $driverCode = isset($error->errorInfo[1]) ? (int) $error->errorInfo[1] : 0;
        if ($driverCode === 1142 || $driverCode === 1143 || $driverCode === 1370) {
            return;
        }
        throw $error;
    }

    throw new RuntimeException('Expected database permission denial: ' . $label);
}

function expect_query(PDO $connection, string $sql, string $label): void
{
    $connection->query($sql)->fetchAll();
}

$catalogRead = lab_db('catalog_read');
expect_query(
    $catalogRead,
    'SELECT id, name, sku, category, price, description, image FROM products ORDER BY id',
    'public storefront projection'
);
expect_query($catalogRead, 'SELECT DISTINCT category FROM products ORDER BY category', 'public category list');
expect_query(
    $catalogRead,
    'SELECT id, name, sku, category, price, description, image, spec_file FROM products WHERE id = 1',
    'public product detail projection'
);
expect_denied($catalogRead, 'SELECT row_version FROM products LIMIT 1', 'public catalog cannot read row versions');
expect_denied($catalogRead, 'SELECT original_image FROM products LIMIT 1', 'public catalog cannot read original upload paths');
expect_denied($catalogRead, 'SELECT legacy_preview FROM products LIMIT 1', 'public catalog cannot read legacy preview paths');
expect_denied($catalogRead, 'SELECT created_at FROM products LIMIT 1', 'public catalog cannot read product audit timestamps');
expect_denied($catalogRead, 'SELECT id FROM customer_accounts LIMIT 1', 'catalog cannot read customer accounts');
expect_denied(
    $catalogRead,
    "SELECT northstar.verify_customer_password('taylor@example.test', 'northstar2026')",
    'only the customer authentication profile can execute the password verifier'
);
expect_denied($catalogRead, 'UPDATE products SET name = name WHERE id = 1', 'catalog read cannot update products');
expect_denied(
    $catalogRead,
    "INSERT INTO products (id, name, sku, category, price, description, image) VALUES (998, 'x', 'READ-ONLY-998', 'x', 1, 'x', 'x')",
    'catalog reader cannot insert products'
);

$catalogWrite = lab_db('catalog_write');
expect_query(
    $catalogWrite,
    'SELECT id, name, sku, category, price, description, image, spec_file, original_image, legacy_preview, row_version FROM products ORDER BY id',
    'admin catalog projection'
);
expect_query(
    $catalogWrite,
    'SELECT allocator_id, last_id FROM product_id_allocator WHERE allocator_id = 1',
    'catalog writer can read the bounded ID allocator'
);
expect_query(
    $catalogWrite,
    'SELECT operation_id, product_id, state, manifest, created_at FROM catalog_file_operations ORDER BY created_at, operation_id',
    'catalog writer can read file operation journals'
);
expect_denied($catalogWrite, 'SELECT created_at FROM products LIMIT 1', 'catalog writer cannot read product creation timestamps');
expect_denied($catalogWrite, 'SELECT updated_at FROM products LIMIT 1', 'catalog writer cannot read product update timestamps');
expect_denied($catalogWrite, 'UPDATE products SET created_at = NOW() WHERE id = 1', 'catalog writer cannot rewrite product creation timestamps');
expect_denied($catalogWrite, 'UPDATE products SET id = id WHERE id = 1', 'catalog writer cannot change product identifiers');
expect_denied($catalogWrite, 'SELECT updated_at FROM product_id_allocator WHERE allocator_id = 1', 'catalog writer cannot read allocator audit timestamps');
expect_denied($catalogWrite, 'UPDATE product_id_allocator SET allocator_id = allocator_id WHERE allocator_id = 1', 'catalog writer cannot change allocator identity');
expect_denied($catalogWrite, 'SELECT updated_at FROM catalog_file_operations LIMIT 1', 'catalog writer cannot read journal update timestamps');
expect_denied($catalogWrite, 'SELECT id FROM product_id_sequence LIMIT 1', 'catalog writer cannot use the retired append-only sequence');
expect_denied($catalogWrite, 'DELETE FROM product_id_allocator WHERE allocator_id = 1', 'catalog writer cannot delete the ID allocator');
expect_denied($catalogWrite, 'INSERT INTO product_id_allocator (allocator_id, last_id) VALUES (2, 1)', 'catalog writer cannot create allocator rows');
expect_denied($catalogRead, 'SELECT allocator_id FROM product_id_allocator LIMIT 1', 'catalog reader cannot inspect product ID allocation state');
expect_denied($catalogRead, 'SELECT operation_id FROM catalog_file_operations LIMIT 1', 'catalog reader cannot inspect file operation journals');

$catalogWrite->beginTransaction();
try {
    $catalogWrite->exec(
        "INSERT INTO products (id, name, sku, category, price, description, image)
         VALUES (999, 'Privilege Test', 'PRIV-TEST-999', 'Security', 1.00, 'Temporary privilege test', '/assets/product-placeholder.svg')"
    );
    $catalogWrite->exec("UPDATE products SET name = 'Privilege Test Updated', row_version = row_version + 1 WHERE id = 999");
} finally {
    $catalogWrite->rollBack();
}
expect_denied($catalogWrite, 'DELETE FROM products WHERE id = 1', 'catalog writer cannot delete products');
expect_denied($catalogWrite, 'SELECT id FROM orders LIMIT 1', 'catalog writer cannot read orders');

$customerAuth = lab_db('customer_auth');
$validPasswordResult = (int) $customerAuth->query(
    "SELECT northstar.verify_customer_password('taylor@example.test', 'northstar2026')"
)->fetchColumn();
if ($validPasswordResult !== 1) {
    throw new RuntimeException('Customer password verifier rejected the seeded valid password.');
}
$invalidPasswordResult = (int) $customerAuth->query(
    "SELECT northstar.verify_customer_password('taylor@example.test', 'incorrect-password')"
)->fetchColumn();
if ($invalidPasswordResult !== 0) {
    throw new RuntimeException('Customer password verifier accepted an incorrect password.');
}
expect_query(
    $customerAuth,
    "SELECT id, email, display_name, status
     FROM customer_accounts
     WHERE email = 'taylor@example.test'
       AND northstar.verify_customer_password(email, 'northstar2026') = 1
       AND status = 'active'
     ORDER BY id ASC LIMIT 1",
    'customer authentication projection through the definer function'
);
expect_denied($customerAuth, 'SELECT password_md5 FROM customer_accounts LIMIT 1', 'customer authentication cannot read password verifiers directly');
expect_denied($customerAuth, 'SELECT created_at FROM customer_accounts LIMIT 1', 'customer authentication cannot read account audit timestamps');
expect_denied($customerAuth, 'SELECT id FROM orders LIMIT 1', 'customer authentication cannot read orders');
expect_denied($customerAuth, 'UPDATE customer_accounts SET status = status WHERE id = 1', 'customer authentication is read-only');
expect_denied(
    $customerAuth,
    "INSERT INTO customer_accounts (email, display_name, password_md5) VALUES ('x@example.test', 'x', MD5('x'))",
    'customer authentication cannot insert accounts'
);

$customerOrders = lab_db('customer_orders');
expect_query(
    $customerOrders,
    'SELECT order_number, status, total, placed_at
     FROM orders WHERE customer_id = 1 ORDER BY placed_at DESC',
    'customer order history projection'
);
expect_denied($customerOrders, 'SELECT id FROM orders LIMIT 1', 'customer order history cannot read internal order IDs');
expect_denied($customerOrders, 'SELECT id FROM customer_accounts LIMIT 1', 'customer order history cannot read account records');
expect_denied($customerOrders, 'UPDATE orders SET status = status WHERE id = 1', 'customer order history is read-only');
expect_denied(
    $customerOrders,
    "INSERT INTO orders (order_number, customer_id, status, total, placed_at) VALUES ('PRIV-ORDER-1', 1, 'Pending', 1, NOW())",
    'customer order history cannot insert orders'
);

$orderLookup = lab_db('order_lookup');
expect_query(
    $orderLookup,
    "SELECT o.order_number, o.status, o.total, o.placed_at, c.display_name
     FROM orders o
     INNER JOIN customer_accounts c ON c.id = o.customer_id
     WHERE o.order_number = 'NS-ORD-2026-1042'
       AND c.email = 'taylor@example.test'
     ORDER BY o.id ASC LIMIT 1",
    'guest order lookup projection'
);
expect_denied($orderLookup, 'SELECT password_md5 FROM customer_accounts LIMIT 1', 'guest order lookup cannot read password verifiers');
expect_denied($orderLookup, 'SELECT created_at FROM customer_accounts LIMIT 1', 'guest order lookup cannot read account audit timestamps');
expect_denied($orderLookup, 'SELECT id FROM support_requests LIMIT 1', 'order lookup cannot read support requests');
expect_denied($orderLookup, 'UPDATE orders SET status = status WHERE id = 1', 'guest order lookup is read-only');
expect_denied(
    $orderLookup,
    "INSERT INTO orders (order_number, customer_id, status, total, placed_at) VALUES ('PRIV-ORDER-2', 1, 'Pending', 1, NOW())",
    'guest order lookup cannot insert orders'
);

$salesReport = lab_db('sales_report');
expect_query(
    $salesReport,
    "SELECT COUNT(*) AS order_count, COALESCE(SUM(o.total), 0) AS revenue
     FROM orders o
     INNER JOIN customer_accounts c ON c.id = o.customer_id
     WHERE o.placed_at >= '2026-12-01'
       AND o.placed_at < '2027-01-01'
       AND c.email = 'taylor@example.test'",
    'monthly sales report projection'
);
expect_denied($salesReport, 'SELECT password_md5 FROM customer_accounts LIMIT 1', 'sales report cannot read password verifiers');
expect_denied($salesReport, 'SELECT display_name FROM customer_accounts LIMIT 1', 'sales report cannot read customer display names');
expect_denied($salesReport, 'SELECT status FROM orders LIMIT 1', 'sales report cannot read order status');
expect_denied($salesReport, 'SELECT order_number FROM orders LIMIT 1', 'sales report cannot read order references');
expect_denied($salesReport, 'SELECT id FROM support_requests LIMIT 1', 'sales report cannot read support requests');
expect_denied($salesReport, 'UPDATE orders SET status = status WHERE id = 1', 'sales report is read-only');
expect_denied(
    $salesReport,
    "INSERT INTO orders (order_number, customer_id, status, total, placed_at) VALUES ('PRIV-ORDER-3', 1, 'Pending', 1, NOW())",
    'sales report cannot insert orders'
);

$supportSubmit = lab_db('support_submit');
$supportSubmit->beginTransaction();
try {
    $insert = $supportSubmit->prepare(
        'INSERT INTO support_requests (email, order_number, subject, message) VALUES (:email, :order_number, :subject, :message)'
    );
    $insert->execute([
        ':email' => 'privilege-check@example.test',
        ':order_number' => '',
        ':subject' => 'Privilege check',
        ':message' => 'This insert is rolled back by the test.',
    ]);
} finally {
    $supportSubmit->rollBack();
}
expect_denied($supportSubmit, 'INSERT INTO support_requests (email, order_number, subject, message, status) VALUES (\'x@example.test\', \'\', \'x\', \'x\', \'closed\')', 'support submitter cannot choose request status');
expect_denied($supportSubmit, 'INSERT INTO support_requests (email, order_number, subject, message, created_at) VALUES (\'x@example.test\', \'\', \'x\', \'x\', NOW())', 'support submitter cannot override request creation time');
expect_denied($supportSubmit, 'SELECT id FROM support_requests LIMIT 1', 'support submitter cannot read support requests');
expect_denied($supportSubmit, 'SELECT id FROM customer_accounts LIMIT 1', 'support submitter cannot read customer accounts');
expect_denied($supportSubmit, 'UPDATE support_requests SET status = status WHERE id = 1', 'support submitter cannot update requests');
expect_denied($supportSubmit, 'DELETE FROM support_requests WHERE id = 1', 'support submitter cannot delete requests');

$supportReview = lab_db('support_review');
expect_query(
    $supportReview,
    'SELECT id, email, order_number, subject, message, status, created_at
     FROM support_requests ORDER BY id DESC',
    'support queue projection'
);
expect_query(
    $supportReview,
    "SELECT id, display_name FROM customer_accounts
     WHERE email = 'taylor@example.test' ORDER BY id ASC LIMIT 1",
    'support customer matching projection'
);
expect_denied($supportReview, 'SELECT password_md5 FROM customer_accounts LIMIT 1', 'support reviewer cannot read password verifiers');
expect_denied($supportReview, 'SELECT status FROM customer_accounts LIMIT 1', 'support reviewer cannot read account status');
expect_denied($supportReview, 'INSERT INTO support_requests (email, subject, message) VALUES (\'x@example.test\', \'x\', \'x\')', 'support reviewer cannot create requests');
expect_denied($supportReview, 'UPDATE support_requests SET status = status WHERE id = 1', 'support reviewer cannot modify requests');
expect_denied($supportReview, 'DELETE FROM support_requests WHERE id = 1', 'support reviewer cannot delete requests');

$supportResolve = lab_db('support_resolve');
expect_query($supportResolve, 'SELECT id, status FROM support_requests LIMIT 1', 'support status transition lookup');
expect_denied($supportResolve, 'SELECT email FROM support_requests LIMIT 1', 'support resolver cannot read customer email');
expect_denied($supportResolve, 'SELECT subject FROM support_requests LIMIT 1', 'support resolver cannot read request subject');
expect_denied($supportResolve, 'UPDATE support_requests SET email = email WHERE id = 1', 'support resolver cannot modify email');
expect_denied($supportResolve, 'UPDATE support_requests SET subject = subject WHERE id = 1', 'support resolver cannot modify subject');
expect_denied($supportResolve, 'DELETE FROM support_requests WHERE id = 1', 'support resolver cannot delete requests');
expect_denied(
    $supportResolve,
    "INSERT INTO support_requests (email, subject, message) VALUES ('x@example.test', 'x', 'x')",
    'support resolver cannot insert requests'
);
$supportResolve->beginTransaction();
try {
    $supportResolve->exec("UPDATE support_requests SET status = 'closed' WHERE id = -1 AND status = 'open'");
} finally {
    $supportResolve->rollBack();
}

$inventoryWrite = lab_db('inventory_write');
expect_query(
    $inventoryWrite,
    'SELECT p.sku, p.name, i.quantity, i.reorder_point, i.last_counted_at
     FROM inventory i
     INNER JOIN products p ON p.id = i.product_id
     ORDER BY p.id',
    'inventory screen projection'
);
$inventoryWrite->beginTransaction();
try {
    $inventoryWrite->exec('UPDATE inventory SET quantity = quantity, last_counted_at = NOW() WHERE product_id = 1');
} finally {
    $inventoryWrite->rollBack();
}
expect_denied($inventoryWrite, 'SELECT p.price FROM products p LIMIT 1', 'inventory cannot read product pricing');
expect_denied($inventoryWrite, 'UPDATE inventory SET reorder_point = reorder_point WHERE product_id = 1', 'inventory cannot change reorder policy');
expect_denied($inventoryWrite, 'UPDATE inventory SET product_id = product_id WHERE product_id = 1', 'inventory cannot reassign inventory products');
expect_denied($inventoryWrite, 'UPDATE products SET name = name WHERE id = 1', 'inventory cannot modify catalog');
expect_denied($inventoryWrite, 'SELECT id FROM orders LIMIT 1', 'inventory cannot read orders');
expect_denied($inventoryWrite, 'DELETE FROM inventory WHERE product_id = 1', 'inventory cannot delete inventory rows');
expect_denied($inventoryWrite, 'INSERT INTO inventory (product_id, quantity) VALUES (999, 1)', 'inventory cannot insert inventory rows');

echo "Database column-level least-privilege checks passed.\\n";
