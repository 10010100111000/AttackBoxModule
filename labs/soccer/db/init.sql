CREATE DATABASE IF NOT EXISTS soccer_db;
CREATE USER IF NOT EXISTS 'ticket_reader'@'127.0.0.1' IDENTIFIED BY 'ticket_reader_pass';
GRANT SELECT ON soccer_db.* TO 'ticket_reader'@'127.0.0.1';
USE soccer_db;
CREATE TABLE IF NOT EXISTS tickets (id INT PRIMARY KEY, event_name VARCHAR(100) NOT NULL);
CREATE TABLE IF NOT EXISTS accounts (id INT PRIMARY KEY AUTO_INCREMENT, username VARCHAR(50), password VARCHAR(120), email VARCHAR(100), goal VARCHAR(100) NOT NULL DEFAULT '');
INSERT IGNORE INTO tickets VALUES (86881, 'City Cup Final'),(86882,'Derby Night'),(86883,'Junior League');
-- Real supporter signup data separate from the intentional Challenge Flag account.
CREATE TABLE IF NOT EXISTS supporters (
  id INT AUTO_INCREMENT PRIMARY KEY,
  username VARCHAR(20) NOT NULL UNIQUE,
  password_hash VARCHAR(180) NOT NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE USER IF NOT EXISTS 'supporter_app'@'127.0.0.1' IDENTIFIED BY 'supporter_local_only_2022';
GRANT SELECT, INSERT ON soccer_db.supporters TO 'supporter_app'@'127.0.0.1';
INSERT IGNORE INTO accounts (id,username,password,email,goal) VALUES (1,'player','PlayerOftheMatch2022','player@player.htb','TTP{n6x3k5v2p7q4wzya}');
