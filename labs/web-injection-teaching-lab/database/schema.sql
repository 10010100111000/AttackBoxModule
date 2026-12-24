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
