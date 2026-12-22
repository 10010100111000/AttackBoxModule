CREATE DATABASE IF NOT EXISTS footprinting;
CREATE USER IF NOT EXISTS 'mysql'@'%' IDENTIFIED BY 'password';
GRANT SELECT ON footprinting.* TO 'mysql'@'%';
USE footprinting;
CREATE TABLE IF NOT EXISTS audit_marker (
  id INT NOT NULL PRIMARY KEY,
  marker VARCHAR(128) NOT NULL
);
INSERT IGNORE INTO audit_marker (id, marker)
VALUES (1, 'TTP{footprinting_mysql_1e72d4}');
FLUSH PRIVILEGES;
