CREATE DATABASE IF NOT EXISTS northstar
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

CREATE USER IF NOT EXISTS 'northstar_app'@'127.0.0.1'
  IDENTIFIED BY 'northstar-lab-74';

GRANT SELECT, INSERT, UPDATE, DELETE
  ON northstar.* TO 'northstar_app'@'127.0.0.1';

FLUSH PRIVILEGES;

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
    PRIMARY KEY (id),
    UNIQUE KEY uq_products_sku (sku),
    KEY idx_products_category (category),
    KEY idx_products_price (price)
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

INSERT IGNORE INTO inventory (product_id, quantity, reorder_point) VALUES
    (1, 17, 5),
    (2, 12, 4),
    (3, 8, 6),
    (4, 23, 8),
    (5, 45, 12),
    (6, 6, 3);
