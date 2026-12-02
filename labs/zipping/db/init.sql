CREATE DATABASE IF NOT EXISTS zipping;
CREATE USER IF NOT EXISTS 'shop'@'127.0.0.1' IDENTIFIED BY 'ZippingLocalDbOnly2023!';
GRANT SELECT ON zipping.* TO 'shop'@'127.0.0.1';
GRANT FILE ON *.* TO 'shop'@'127.0.0.1';
USE zipping;
CREATE TABLE IF NOT EXISTS products (
 id INT PRIMARY KEY, name VARCHAR(160), description TEXT,
 price DECIMAL(10,2), rrp DECIMAL(10,2),
 quantity INT, img VARCHAR(100), date_added DATETIME
);
INSERT IGNORE INTO products VALUES
 (1,'Classic Leather','A timeless watch with polished details.',189.00,249.00,12,'classic',NOW()),
 (2,'Sport Chronograph','Built for everyday routines.',249.00,329.00,8,'sport',NOW()),
 (3,'Minimal Silver','An understated contemporary finish.',139.00,179.00,16,'silver',NOW()),
 (4,'Heritage Gold','A refined metal watch.',299.00,389.00,6,'gold',NOW());

-- Internal campaign notes are real application data, not rendered on the storefront.
CREATE TABLE IF NOT EXISTS internal_notes (
 id INT PRIMARY KEY,
 note VARCHAR(160) NOT NULL
);
INSERT IGNORE INTO internal_notes (id, note) VALUES (1, 'TTP{qp2azynnoy42yge4}');
-- Functional storefront orders; these contain ordinary customer data, never Flags.
CREATE TABLE IF NOT EXISTS orders (
  id INT AUTO_INCREMENT PRIMARY KEY,
  receipt_token CHAR(32) NOT NULL UNIQUE,
  customer_name VARCHAR(120) NOT NULL,
  customer_email VARCHAR(190) NOT NULL,
  shipping_address VARCHAR(500) NOT NULL,
  state VARCHAR(20) NOT NULL DEFAULT 'received',
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS order_items (
  id INT AUTO_INCREMENT PRIMARY KEY,
  order_id INT NOT NULL,
  product_id INT NOT NULL,
  quantity INT NOT NULL,
  unit_price DECIMAL(10,2) NOT NULL,
  FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE,
  FOREIGN KEY (product_id) REFERENCES products(id)
);
GRANT INSERT ON zipping.orders TO 'shop'@'127.0.0.1';
GRANT INSERT ON zipping.order_items TO 'shop'@'127.0.0.1';
FLUSH PRIVILEGES;
