CREATE DATABASE IF NOT EXISTS soccer_db;
CREATE USER IF NOT EXISTS 'ticket_reader'@'127.0.0.1' IDENTIFIED BY 'ticket_reader_pass';
GRANT SELECT ON soccer_db.* TO 'ticket_reader'@'127.0.0.1';
USE soccer_db;

CREATE TABLE IF NOT EXISTS tickets (
  id INT PRIMARY KEY,
  event_name VARCHAR(100) NOT NULL
);
INSERT IGNORE INTO tickets VALUES
  (86881, 'City Cup Final'),
  (86882, 'Derby Night'),
  (86883, 'Junior League');

-- Public match information is normal supporter-facing business data.
CREATE TABLE IF NOT EXISTS matches (
  id INT PRIMARY KEY,
  home_team VARCHAR(100) NOT NULL,
  away_team VARCHAR(100) NOT NULL,
  home_score TINYINT UNSIGNED NULL,
  away_score TINYINT UNSIGNED NULL,
  match_date DATETIME NOT NULL,
  venue VARCHAR(120) NOT NULL,
  status ENUM('completed','upcoming') NOT NULL
);
INSERT IGNORE INTO matches
  (id,home_team,away_team,home_score,away_score,match_date,venue,status)
VALUES
  (1,'City FC','United FC',2,1,'2022-12-10 19:00:00','City Stadium','completed'),
  (2,'Northside FC','Southside FC',NULL,NULL,'2022-12-17 19:00:00','North Arena','upcoming');

CREATE TABLE IF NOT EXISTS accounts (
  id INT PRIMARY KEY AUTO_INCREMENT,
  username VARCHAR(50),
  password VARCHAR(120),
  email VARCHAR(100),
  goal VARCHAR(100) NOT NULL DEFAULT ''
);

-- The Challenge Flag is held in the real player account row, not a standalone file.
INSERT IGNORE INTO accounts (id,username,password,email,goal)
VALUES (1,'player','PlayerOftheMatch2022','player@player.htb','TTP{n6x3k5v2p7q4wzya}');

-- Normal supporter accounts have scrypt password hashes and one assigned ticket.
CREATE TABLE IF NOT EXISTS supporters (
  id INT AUTO_INCREMENT PRIMARY KEY,
  username VARCHAR(20) NOT NULL UNIQUE,
  password_hash VARCHAR(180) NOT NULL,
  ticket_id INT NOT NULL UNIQUE,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_supporter_ticket FOREIGN KEY (ticket_id) REFERENCES tickets(id)
);

CREATE USER IF NOT EXISTS 'supporter_app'@'127.0.0.1' IDENTIFIED BY 'supporter_local_only_2022';
GRANT SELECT, INSERT ON soccer_db.supporters TO 'supporter_app'@'127.0.0.1';
GRANT INSERT ON soccer_db.tickets TO 'supporter_app'@'127.0.0.1';
FLUSH PRIVILEGES;
