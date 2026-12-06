CREATE DATABASE IF NOT EXISTS checkout CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE DATABASE IF NOT EXISTS storefront CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE checkout;

-- The original checkout database has a three-column product table.
CREATE TABLE IF NOT EXISTS product (
  id INT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  code VARCHAR(24) NOT NULL UNIQUE,
  price DECIMAL(10,2) NOT NULL
) ENGINE=InnoDB;

-- The original checkout database has a three-column user table.
CREATE TABLE IF NOT EXISTS user (
  id INT UNSIGNED NOT NULL PRIMARY KEY,
  username VARCHAR(80) NOT NULL UNIQUE,
  password CHAR(32) NOT NULL
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS challenge_flag (
  name VARCHAR(32) NOT NULL PRIMARY KEY,
  flag VARCHAR(80) NOT NULL
) ENGINE=InnoDB;

INSERT INTO product (id,code,price) VALUES
(1,'53GG2EF8',23.90),
(2,'AUDIO884',45.90),
(3,'USBC7721',18.90),
(4,'LAMP2026',13.90),
(5,'CUP44008',4.90),
(6,'DESK0091',7.90),
(7,'TRAVEL550',25.90),
(8,'BOTTLE208',8.90),
(9,'MOUSE007',9.90),
(10,'WRIST900',5.90)
ON DUPLICATE KEY UPDATE code=VALUES(code),price=VALUES(price);

INSERT INTO user (id,username,password) VALUES
(1,'james_mason','fc895d4eddc2fc12f995e18c865cf273'),
(999,'web_flag','__WEB_FLAG__')
ON DUPLICATE KEY UPDATE username=VALUES(username),password=VALUES(password);

INSERT INTO challenge_flag (name,flag) VALUES ('web','__WEB_FLAG__')
ON DUPLICATE KEY UPDATE flag=VALUES(flag);

USE storefront;

-- Storefront presentation and support data are TryToPwn reconstruction additions.
CREATE TABLE IF NOT EXISTS product (
  id INT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  code VARCHAR(24) NOT NULL UNIQUE,
  price DECIMAL(10,2) NOT NULL,
  name VARCHAR(120) NOT NULL,
  category_id INT NOT NULL,
  category_name VARCHAR(80) NOT NULL,
  description TEXT NOT NULL,
  stock INT NOT NULL DEFAULT 0
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS orders (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  customer_name VARCHAR(120) NOT NULL,
  email VARCHAR(190) NOT NULL,
  card_last4 CHAR(4) NOT NULL,
  total DECIMAL(10,2) NOT NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS order_items (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  order_id BIGINT UNSIGNED NOT NULL,
  product_id INT UNSIGNED NOT NULL,
  product_name VARCHAR(120) NOT NULL,
  quantity INT NOT NULL,
  unit_price DECIMAL(10,2) NOT NULL
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS contact_messages (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  sender_name VARCHAR(120) NOT NULL,
  email VARCHAR(190) NOT NULL,
  message TEXT NOT NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

INSERT INTO product (id,code,price,name,category_id,category_name,description,stock) VALUES
(1,'53GG2EF8',23.90,'无线机械键盘',1,'数码配件','紧凑布局，适合办公与日常使用。',24),
(2,'AUDIO884',45.90,'无线降噪耳机',1,'数码配件','轻量化耳罩与主动降噪，适合通勤。',18),
(3,'USBC7721',18.90,'USB-C 扩展坞',1,'数码配件','多接口扩展，适合桌面办公。',31),
(4,'LAMP2026',13.90,'桌面 LED 台灯',2,'家居用品','亮度可调，色温可选。',16),
(5,'CUP44008',4.90,'陶瓷咖啡杯',2,'家居用品','日常使用的简洁陶瓷杯。',50),
(6,'DESK0091',7.90,'桌面收纳架',2,'家居用品','整理文具、线材和桌面小物。',27),
(7,'TRAVEL550',25.90,'轻量旅行背包',3,'户外出行','多隔层设计，适合短途出行。',12),
(8,'BOTTLE208',8.90,'便携保温水壶',3,'户外出行','双层保温结构，适合日常携带。',40),
(9,'MOUSE007',9.90,'无线光学鼠标',4,'办公设备','静音按键与可调 DPI。',35),
(10,'WRIST900',5.90,'人体工学腕托',4,'办公设备','柔软支撑，适合长时间键盘输入。',22)
ON DUPLICATE KEY UPDATE name=VALUES(name),price=VALUES(price),stock=VALUES(stock);

CREATE USER IF NOT EXISTS 'checkout_app'@'localhost' IDENTIFIED BY 'checkout-app-pass';
ALTER USER 'checkout_app'@'localhost' IDENTIFIED BY 'checkout-app-pass';
GRANT SELECT,INSERT,UPDATE,DELETE ON checkout.* TO 'checkout_app'@'localhost';

CREATE USER IF NOT EXISTS 'storefront_app'@'localhost' IDENTIFIED BY 'storefront-app-pass';
ALTER USER 'storefront_app'@'localhost' IDENTIFIED BY 'storefront-app-pass';
GRANT SELECT,INSERT,UPDATE,DELETE ON storefront.* TO 'storefront_app'@'localhost';

FLUSH PRIVILEGES;
