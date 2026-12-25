CREATE DATABASE IF NOT EXISTS monitorsthree_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER IF NOT EXISTS 'app_user'@'127.0.0.1' IDENTIFIED BY 'php_app_password';
GRANT SELECT ON monitorsthree_db.* TO 'app_user'@'127.0.0.1';
USE monitorsthree_db;
CREATE TABLE IF NOT EXISTS users (
 id INT NOT NULL PRIMARY KEY, dob DATE NOT NULL, email VARCHAR(190) NOT NULL,
 name VARCHAR(120) NOT NULL, salary DECIMAL(10,2) NOT NULL,
 password CHAR(32) NOT NULL, username VARCHAR(64) NOT NULL UNIQUE,
 position VARCHAR(120) NOT NULL, start_date DATE NOT NULL
);
CREATE TABLE IF NOT EXISTS customers (
 id INT PRIMARY KEY, company VARCHAR(160), contact_name VARCHAR(120),
 email VARCHAR(190), phone VARCHAR(40), status VARCHAR(32), created_at DATE
);
CREATE TABLE IF NOT EXISTS invoices (
 id INT PRIMARY KEY, invoice_number VARCHAR(32), customer_id INT,
 amount DECIMAL(10,2), status VARCHAR(32), due_date DATE, created_at DATE
);
CREATE TABLE IF NOT EXISTS tasks (
 id INT PRIMARY KEY, title VARCHAR(180), assigned_to VARCHAR(120),
 status VARCHAR(32), priority VARCHAR(24), due_date DATE
);
CREATE TABLE IF NOT EXISTS invoice_tasks (invoice_id INT, task_id INT, PRIMARY KEY(invoice_id,task_id));
CREATE TABLE IF NOT EXISTS changelog (
 id INT PRIMARY KEY, version VARCHAR(32), created_at DATE,
 summary VARCHAR(255), internal_reference VARCHAR(255) NOT NULL DEFAULT ''
);
INSERT INTO users VALUES
(2,'1978-04-25','marcus@monitorsthree.ttp','Marcus Higgins',320800.00,'31a181c8372e3afc59dab863430610e8','admin','Super User','2021-01-12'),
(5,'1985-02-15','mwatson@monitorsthree.ttp','Michael Watson',75000.00,'c585d01f2eb3e6e1073e92023088a3dd','mwatson','Website Administrator','2021-05-10'),
(6,'1990-07-30','janderson@monitorsthree.ttp','Jennifer Anderson',68000.00,'1e68b6eb86b45f6d92f8f292428f77ac','janderson','Network Engineer','2021-06-20'),
(7,'1982-11-23','dthompson@monitorsthree.ttp','David Thompson',83000.00,'633b683cc128fe244b00f176c8a950f5','dthompson','Database Manager','2022-09-15')
ON DUPLICATE KEY UPDATE email=VALUES(email),name=VALUES(name),password=VALUES(password);
INSERT INTO customers VALUES
(1,'Northbridge Logistics','Olivia Grant','olivia@northbridge.example','+1-202-555-0101','Active','2023-08-12'),
(2,'Meridian Health Group','Ethan Cole','ethan@meridian.example','+1-202-555-0102','Active','2023-10-03')
ON DUPLICATE KEY UPDATE company=VALUES(company);
INSERT INTO invoices VALUES
(1,'MT-24031',1,12800.00,'Paid','2024-06-10','2024-05-10'),
(2,'MT-24032',2,24600.00,'Pending','2024-06-18','2024-05-18')
ON DUPLICATE KEY UPDATE amount=VALUES(amount);
INSERT INTO tasks VALUES
(1,'Core switch replacement','Marcus Higgins','In Progress','High','2024-06-14'),
(2,'Wireless coverage review','Mark Watson','Scheduled','Medium','2024-06-20')
ON DUPLICATE KEY UPDATE title=VALUES(title);
INSERT INTO changelog VALUES
(1,'2.4.0','2024-05-26','Updated monitoring node inventory and refreshed service credentials.','TTP{monitorsweb4h2qx}'),
(2,'2.3.2','2024-04-12','Improved invoice reconciliation and reporting.','')
ON DUPLICATE KEY UPDATE summary=VALUES(summary),internal_reference=VALUES(internal_reference);
