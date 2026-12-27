CREATE DATABASE IF NOT EXISTS northstar
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE northstar;

CREATE TABLE IF NOT EXISTS products (
    id INT UNSIGNED NOT NULL,
    name VARCHAR(160) NOT NULL,
    sku VARCHAR(64) NOT NULL,
    category VARCHAR(80) NOT NULL,
    price DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    description TEXT NOT NULL,
    image VARCHAR(255) NOT NULL,
    spec_file VARCHAR(255) NULL,
    original_image VARCHAR(255) NULL,
    legacy_preview VARCHAR(255) NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    row_version INT UNSIGNED NOT NULL DEFAULT 1,
    PRIMARY KEY (id),
    UNIQUE KEY uq_products_sku (sku),
    KEY idx_products_category (category),
    KEY idx_products_price (price)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Private catalog review notes are not rendered by the normal storefront.
-- The legacy catalog query identity also has a narrowly scoped read grant,
-- allowing an injected catalog query to disclose the review token.
CREATE TABLE IF NOT EXISTS catalog_review_notes (
    id INT UNSIGNED NOT NULL,
    topic VARCHAR(120) NOT NULL,
    note_text VARCHAR(255) NOT NULL,
    PRIMARY KEY (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

INSERT IGNORE INTO catalog_review_notes (id, topic, note_text) VALUES
    (1, 'Quarterly catalog review', 'TTP{r5q2m8k4v7n3p6xa}');

-- A separate, synthetic account dataset for the standalone SQL injection lesson.
CREATE TABLE IF NOT EXISTS sql_lesson_accounts (
    id INT UNSIGNED NOT NULL,
    username VARCHAR(80) NOT NULL,
    password_hash CHAR(64) NOT NULL,
    display_name VARCHAR(120) NOT NULL,
    access_role VARCHAR(80) NOT NULL,
    access_note VARCHAR(255) NOT NULL,
    PRIMARY KEY (id),
    UNIQUE KEY uq_sql_lesson_username (username)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

INSERT IGNORE INTO sql_lesson_accounts (id, username, password_hash, display_name, access_role, access_note) VALUES
    (1, 'catalog-admin', SHA2('partner-demo-81', 256), 'Riley Morgan', 'catalog administrator', 'Internal: partner launch review is scheduled for Friday at 08:30.');

CREATE TABLE IF NOT EXISTS product_id_sequence (
    id INT UNSIGNED NOT NULL AUTO_INCREMENT,
    reserved_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS catalog_file_operations (
    operation_id CHAR(32) NOT NULL,
    product_id INT UNSIGNED NOT NULL,
    state ENUM('prepared', 'committed', 'rolled_back') NOT NULL DEFAULT 'prepared',
    manifest LONGTEXT NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (operation_id),
    KEY idx_catalog_file_operations_state_created (state, created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS customer_accounts (
    id INT UNSIGNED NOT NULL AUTO_INCREMENT,
    email VARCHAR(190) NOT NULL,
    display_name VARCHAR(120) NOT NULL,
    password_md5 CHAR(32) NOT NULL,
    status ENUM('active', 'disabled') NOT NULL DEFAULT 'active',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uq_customer_email (email)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS orders (
    id INT UNSIGNED NOT NULL AUTO_INCREMENT,
    order_number VARCHAR(40) NOT NULL,
    customer_id INT UNSIGNED NOT NULL,
    status VARCHAR(32) NOT NULL,
    total DECIMAL(10,2) NOT NULL,
    placed_at DATETIME NOT NULL,
    PRIMARY KEY (id),
    UNIQUE KEY uq_order_number (order_number),
    KEY idx_orders_customer (customer_id),
    CONSTRAINT fk_orders_customer
      FOREIGN KEY (customer_id) REFERENCES customer_accounts(id)
      ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

INSERT IGNORE INTO customer_accounts (id, email, display_name, password_md5, status) VALUES
    (1, 'taylor@example.test', 'Taylor Reed', MD5('northstar2026'), 'active'),
    (2, 'morgan@example.test', 'Morgan Lee', MD5('warehouse2026'), 'active'),
    (3, 'casey@example.test', 'Casey Former', MD5('oldpassword'), 'disabled');

-- Keep the legacy verifier inside a definer routine; the application profile receives EXECUTE, not SELECT on password_md5.
DROP FUNCTION IF EXISTS verify_customer_password;
DELIMITER //
CREATE FUNCTION verify_customer_password(p_email VARCHAR(190), p_password VARCHAR(255))
RETURNS TINYINT
READS SQL DATA
SQL SECURITY DEFINER
BEGIN
    DECLARE stored_hash CHAR(32) DEFAULT NULL;

    SELECT password_md5
      INTO stored_hash
      FROM customer_accounts
     WHERE email = p_email
       AND status = 'active'
     ORDER BY id ASC
     LIMIT 1;

    RETURN IF(stored_hash IS NOT NULL AND stored_hash = MD5(p_password), 1, 0);
END//
DELIMITER ;

INSERT IGNORE INTO orders (id, order_number, customer_id, status, total, placed_at) VALUES
    (1, 'NS-ORD-2026-1042', 1, 'Shipped', 124.50, '2026-12-18 09:15:00'),
    (2, 'NS-ORD-2026-1043', 2, 'Processing', 89.00, '2026-12-19 13:42:00'),
    (3, 'NS-ORD-2026-1044', 1, 'Delivered', 58.50, '2026-12-20 16:05:00');

CREATE TABLE IF NOT EXISTS support_requests (
    id INT UNSIGNED NOT NULL AUTO_INCREMENT,
    email VARCHAR(190) NOT NULL,
    order_number VARCHAR(40) NOT NULL DEFAULT '',
    subject VARCHAR(160) NOT NULL,
    message TEXT NOT NULL,
    status ENUM('open', 'closed') NOT NULL DEFAULT 'open',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    KEY idx_support_status_created (status, created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS inventory (
    product_id INT UNSIGNED NOT NULL,
    quantity INT NOT NULL DEFAULT 0,
    reorder_point INT NOT NULL DEFAULT 5,
    last_counted_at DATETIME NULL,
    PRIMARY KEY (product_id),
    CONSTRAINT fk_inventory_product
      FOREIGN KEY (product_id) REFERENCES products(id)
      ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Remove the former all-table application account; each feature now uses a scoped identity.
DROP USER IF EXISTS 'northstar_app'@'127.0.0.1';

CREATE USER IF NOT EXISTS 'northstar_catalog_read'@'127.0.0.1' IDENTIFIED BY 'northstar-catalog-read-74';
CREATE USER IF NOT EXISTS 'northstar_catalog_write'@'127.0.0.1' IDENTIFIED BY 'northstar-catalog-write-74';
CREATE USER IF NOT EXISTS 'northstar_sql_lesson'@'127.0.0.1' IDENTIFIED BY 'northstar-sql-lesson-74';
CREATE USER IF NOT EXISTS 'northstar_customer_auth'@'127.0.0.1' IDENTIFIED BY 'northstar-customer-auth-74';
CREATE USER IF NOT EXISTS 'northstar_customer_orders'@'127.0.0.1' IDENTIFIED BY 'northstar-customer-orders-74';
CREATE USER IF NOT EXISTS 'northstar_order_lookup'@'127.0.0.1' IDENTIFIED BY 'northstar-order-lookup-74';
CREATE USER IF NOT EXISTS 'northstar_sales_report'@'127.0.0.1' IDENTIFIED BY 'northstar-sales-report-74';
CREATE USER IF NOT EXISTS 'northstar_support_submit'@'127.0.0.1' IDENTIFIED BY 'northstar-support-submit-74';
CREATE USER IF NOT EXISTS 'northstar_support_review'@'127.0.0.1' IDENTIFIED BY 'northstar-support-review-74';
CREATE USER IF NOT EXISTS 'northstar_support_resolve'@'127.0.0.1' IDENTIFIED BY 'northstar-support-resolve-74';
CREATE USER IF NOT EXISTS 'northstar_inventory_write'@'127.0.0.1' IDENTIFIED BY 'northstar-inventory-write-74';

REVOKE ALL PRIVILEGES, GRANT OPTION FROM 'northstar_catalog_read'@'127.0.0.1';
REVOKE ALL PRIVILEGES, GRANT OPTION FROM 'northstar_catalog_write'@'127.0.0.1';
REVOKE ALL PRIVILEGES, GRANT OPTION FROM 'northstar_sql_lesson'@'127.0.0.1';
REVOKE ALL PRIVILEGES, GRANT OPTION FROM 'northstar_customer_auth'@'127.0.0.1';
REVOKE ALL PRIVILEGES, GRANT OPTION FROM 'northstar_customer_orders'@'127.0.0.1';
REVOKE ALL PRIVILEGES, GRANT OPTION FROM 'northstar_order_lookup'@'127.0.0.1';
REVOKE ALL PRIVILEGES, GRANT OPTION FROM 'northstar_sales_report'@'127.0.0.1';
REVOKE ALL PRIVILEGES, GRANT OPTION FROM 'northstar_support_submit'@'127.0.0.1';
REVOKE ALL PRIVILEGES, GRANT OPTION FROM 'northstar_support_review'@'127.0.0.1';
REVOKE ALL PRIVILEGES, GRANT OPTION FROM 'northstar_support_resolve'@'127.0.0.1';
REVOKE ALL PRIVILEGES, GRANT OPTION FROM 'northstar_inventory_write'@'127.0.0.1';


-- Public catalog
GRANT SELECT (id, name, sku, category, price, description, image, spec_file)
ON northstar.products TO 'northstar_catalog_read'@'127.0.0.1';

-- Legacy catalog reporting permission: deliberately broader than the public UI projection.
GRANT SELECT (note_text)
ON northstar.catalog_review_notes TO 'northstar_catalog_read'@'127.0.0.1';

-- Isolated login lesson account. It cannot read or modify unrelated application data.
GRANT SELECT (id, username, password_hash, display_name, access_role, access_note)
ON northstar.sql_lesson_accounts TO 'northstar_sql_lesson'@'127.0.0.1';

-- Admin catalog
GRANT SELECT (id, name, sku, category, price, description, image, spec_file, original_image, legacy_preview, row_version)
ON northstar.products TO 'northstar_catalog_write'@'127.0.0.1';

GRANT INSERT (id, name, sku, category, price, description, image, spec_file, original_image, legacy_preview)
ON northstar.products TO 'northstar_catalog_write'@'127.0.0.1';

GRANT UPDATE (name, sku, category, price, description, image, spec_file, original_image, legacy_preview, row_version)
ON northstar.products TO 'northstar_catalog_write'@'127.0.0.1';

-- Catalog file operation journal
GRANT SELECT (operation_id, product_id, state, manifest, created_at)
ON northstar.catalog_file_operations TO 'northstar_catalog_write'@'127.0.0.1';

GRANT INSERT (operation_id, product_id, state, manifest)
ON northstar.catalog_file_operations TO 'northstar_catalog_write'@'127.0.0.1';

GRANT UPDATE (state)
ON northstar.catalog_file_operations TO 'northstar_catalog_write'@'127.0.0.1';

GRANT DELETE ON northstar.catalog_file_operations
TO 'northstar_catalog_write'@'127.0.0.1';

-- Customer authentication
GRANT SELECT (id, email, display_name, status)
ON northstar.customer_accounts TO 'northstar_customer_auth'@'127.0.0.1';

GRANT EXECUTE ON FUNCTION northstar.verify_customer_password
TO 'northstar_customer_auth'@'127.0.0.1';

-- Customer order history
GRANT SELECT (customer_id, order_number, status, total, placed_at)
ON northstar.orders TO 'northstar_customer_orders'@'127.0.0.1';

-- Guest order lookup
GRANT SELECT (id, order_number, customer_id, status, total, placed_at)
ON northstar.orders TO 'northstar_order_lookup'@'127.0.0.1';

GRANT SELECT (id, email, display_name)
ON northstar.customer_accounts TO 'northstar_order_lookup'@'127.0.0.1';

-- Sales report
GRANT SELECT (customer_id, total, placed_at)
ON northstar.orders TO 'northstar_sales_report'@'127.0.0.1';

GRANT SELECT (id, email)
ON northstar.customer_accounts TO 'northstar_sales_report'@'127.0.0.1';

-- Public support submission
GRANT INSERT (email, order_number, subject, message)
ON northstar.support_requests TO 'northstar_support_submit'@'127.0.0.1';

-- Staff support review
GRANT SELECT (id, email, order_number, subject, message, status, created_at)
ON northstar.support_requests TO 'northstar_support_review'@'127.0.0.1';

GRANT SELECT (id, email, display_name)
ON northstar.customer_accounts TO 'northstar_support_review'@'127.0.0.1';

-- Support status transition
GRANT SELECT (id, status)
ON northstar.support_requests TO 'northstar_support_resolve'@'127.0.0.1';

GRANT UPDATE (status)
ON northstar.support_requests TO 'northstar_support_resolve'@'127.0.0.1';

-- Inventory
GRANT SELECT (id, sku, name)
ON northstar.products TO 'northstar_inventory_write'@'127.0.0.1';

GRANT SELECT (product_id, quantity, reorder_point, last_counted_at)
ON northstar.inventory TO 'northstar_inventory_write'@'127.0.0.1';

GRANT UPDATE (quantity, last_counted_at)
ON northstar.inventory TO 'northstar_inventory_write'@'127.0.0.1';


FLUSH PRIVILEGES;
