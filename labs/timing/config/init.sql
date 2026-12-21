CREATE DATABASE IF NOT EXISTS timing_app CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER IF NOT EXISTS 'timing_user'@'127.0.0.1' IDENTIFIED BY 'timing_pass';
GRANT ALL PRIVILEGES ON timing_app.* TO 'timing_user'@'127.0.0.1';
FLUSH PRIVILEGES;

USE timing_app;

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(64) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(32) NOT NULL DEFAULT 'user',
    display_name VARCHAR(128) NOT NULL,
    email VARCHAR(128) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

INSERT INTO users (username, password_hash, role, display_name, email)
VALUES
    ('alice', '$2y$10$fdaz05X/m6dCSS7H6RpQ0OmcT6QaMTzTzQOw/ZtqOtUUmVEb7iVea', 'user', 'Alice', 'alice@example.local'),
    ('admin', '$2y$10$3HJwTu34OEbK9aYd2apZYevtRTJI2WBKmu7BsGhKWJ6tC/icxafPy', 'admin', 'Administrator', 'admin@example.local')
ON DUPLICATE KEY UPDATE username = username;
