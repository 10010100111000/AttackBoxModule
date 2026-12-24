USE northstar;

CREATE TABLE IF NOT EXISTS product_id_allocator (
    allocator_id TINYINT UNSIGNED NOT NULL,
    last_id INT UNSIGNED NOT NULL DEFAULT 0,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (allocator_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

INSERT INTO product_id_allocator (allocator_id, last_id)
SELECT
    1,
    GREATEST(
        COALESCE((SELECT MAX(id) FROM product_id_sequence), 0),
        COALESCE((SELECT MAX(id) FROM products), 0)
    )
ON DUPLICATE KEY UPDATE last_id = GREATEST(last_id, VALUES(last_id));

TRUNCATE TABLE product_id_sequence;
REVOKE ALL PRIVILEGES ON northstar.product_id_sequence FROM 'northstar_catalog_write'@'127.0.0.1';
GRANT SELECT (allocator_id, last_id)
ON northstar.product_id_allocator
TO 'northstar_catalog_write'@'127.0.0.1';

GRANT UPDATE (last_id)
ON northstar.product_id_allocator
TO 'northstar_catalog_write'@'127.0.0.1';
