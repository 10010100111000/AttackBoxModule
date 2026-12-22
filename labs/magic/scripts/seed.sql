CREATE DATABASE IF NOT EXISTS Magic CHARACTER SET latin1;
USE Magic;
CREATE TABLE IF NOT EXISTS login (id int(6) NOT NULL AUTO_INCREMENT, username varchar(50) NOT NULL, password varchar(100) NOT NULL, PRIMARY KEY (id), UNIQUE KEY username (username)) ENGINE=InnoDB DEFAULT CHARSET=latin1;
INSERT INTO login (id,username,password) VALUES (1,'admin','Th3s3usW4sK1ng') ON DUPLICATE KEY UPDATE username=VALUES(username),password=VALUES(password);
CREATE USER IF NOT EXISTS 'theseus'@'localhost' IDENTIFIED BY 'iamkingtheseus';
GRANT ALL PRIVILEGES ON Magic.* TO 'theseus'@'localhost';
FLUSH PRIVILEGES;