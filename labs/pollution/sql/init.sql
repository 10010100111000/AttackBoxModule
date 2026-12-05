CREATE DATABASE IF NOT EXISTS webapp CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE DATABASE IF NOT EXISTS developers CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE DATABASE IF NOT EXISTS pollution_api CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

CREATE USER IF NOT EXISTS 'webapp_user'@'localhost' IDENTIFIED BY 'Str0ngP4ssw0rdB*12@1';
CREATE USER IF NOT EXISTS 'webapp_user'@'127.0.0.1' IDENTIFIED BY 'Str0ngP4ssw0rdB*12@1';
GRANT ALL PRIVILEGES ON webapp.* TO 'webapp_user'@'localhost';
GRANT ALL PRIVILEGES ON developers.* TO 'webapp_user'@'localhost';
GRANT ALL PRIVILEGES ON pollution_api.* TO 'webapp_user'@'localhost';
GRANT ALL PRIVILEGES ON webapp.* TO 'webapp_user'@'127.0.0.1';
GRANT ALL PRIVILEGES ON developers.* TO 'webapp_user'@'127.0.0.1';
GRANT ALL PRIVILEGES ON pollution_api.* TO 'webapp_user'@'127.0.0.1';
FLUSH PRIVILEGES;

USE webapp;
CREATE TABLE IF NOT EXISTS users (
  id INT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  username VARCHAR(64) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  role VARCHAR(16) NOT NULL DEFAULT 'user',
  display_name VARCHAR(100) NOT NULL DEFAULT '',
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;
CREATE TABLE IF NOT EXISTS contact_messages (
  id INT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(100) NOT NULL,
  email VARCHAR(190) NOT NULL,
  message TEXT NOT NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;
CREATE TABLE IF NOT EXISTS api_audit (
  id INT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  actor VARCHAR(64) NOT NULL,
  action VARCHAR(100) NOT NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

USE developers;
CREATE TABLE IF NOT EXISTS developer_users (
  id INT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  username VARCHAR(64) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  display_name VARCHAR(100) NOT NULL
) ENGINE=InnoDB;
CREATE TABLE IF NOT EXISTS integration_records (
  id INT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  service_name VARCHAR(100) NOT NULL,
  environment VARCHAR(40) NOT NULL,
  release_reference VARCHAR(100) NOT NULL,
  integration_token VARCHAR(120) NOT NULL,
  status VARCHAR(32) NOT NULL DEFAULT 'active'
) ENGINE=InnoDB;
INSERT INTO developer_users (username,password_hash,display_name)
VALUES ('developer','$2y$10$kR1gL1g2m4vV7s4g7P4xUuV9Y1M1e8mYw8v6YqfVQ0nYy8p4q7g2K','Developer Account')
ON DUPLICATE KEY UPDATE username=VALUES(username);
INSERT INTO integration_records (service_name,environment,release_reference,integration_token,status)
VALUES ('Pollution API','production','release-2022.12','__WEB_FLAG__','active');

USE pollution_api;
CREATE TABLE IF NOT EXISTS users (
  id INT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  username VARCHAR(64) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  role VARCHAR(16) NOT NULL DEFAULT 'user',
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;
CREATE TABLE IF NOT EXISTS messages (
  id INT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  user_id INT UNSIGNED NOT NULL,
  message_text TEXT NOT NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_messages_user (user_id)
) ENGINE=InnoDB;
