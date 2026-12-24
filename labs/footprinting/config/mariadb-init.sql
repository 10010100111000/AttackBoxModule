CREATE DATABASE IF NOT EXISTS footprinting;
CREATE DATABASE IF NOT EXISTS finance;

DROP USER IF EXISTS 'mysql'@'%';
DROP USER IF EXISTS 'finance_ro'@'%';

CREATE USER IF NOT EXISTS 'mysql'@'127.0.0.1' IDENTIFIED BY 'password';
GRANT SELECT ON footprinting.* TO 'mysql'@'127.0.0.1';

CREATE USER IF NOT EXISTS 'finance_ro'@'127.0.0.1' IDENTIFIED BY 'password';
GRANT SELECT ON finance.* TO 'finance_ro'@'127.0.0.1';

USE footprinting;
CREATE TABLE IF NOT EXISTS audit_marker (
  id INT NOT NULL PRIMARY KEY,
  marker VARCHAR(128) NOT NULL
);
INSERT IGNORE INTO audit_marker (id, marker)
VALUES (1, 'TTP{footprinting_mysql_1e72d4}');

CREATE TABLE IF NOT EXISTS app_config (
  config_key VARCHAR(64) NOT NULL PRIMARY KEY,
  config_value VARCHAR(255) NOT NULL
);
INSERT IGNORE INTO app_config (config_key, config_value)
VALUES
  ('finance_user', 'finance_ro'),
  ('finance_hash_format', 'MySQL 4.1+');
INSERT IGNORE INTO app_config (config_key, config_value)
SELECT 'finance_password_hash', CONCAT('*', UPPER(SHA1(UNHEX(SHA1('password')))));

USE finance;
CREATE TABLE IF NOT EXISTS audit_archive (
  id INT NOT NULL PRIMARY KEY,
  marker VARCHAR(128) NOT NULL
);
INSERT IGNORE INTO audit_archive (id, marker)
VALUES (1, 'TTP{footprinting_mysql_private_4d91a6}');

FLUSH PRIVILEGES;
