CREATE DATABASE IF NOT EXISTS yummy_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

CREATE USER IF NOT EXISTS 'chef'@'127.0.0.1' IDENTIFIED BY '3wDo7gSRZIwIHRxZ!';
GRANT ALL PRIVILEGES ON yummy_db.* TO 'chef'@'127.0.0.1';
GRANT FILE ON *.* TO 'chef'@'127.0.0.1';
FLUSH PRIVILEGES;

USE yummy_db;

CREATE TABLE IF NOT EXISTS users (
    user_id INT NOT NULL AUTO_INCREMENT,
    email VARCHAR(255) NOT NULL UNIQUE,
    password CHAR(64) NOT NULL,
    role_id VARCHAR(64) NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (user_id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS appointments (
    appointment_id INT NOT NULL AUTO_INCREMENT,
    appointment_name VARCHAR(120) NOT NULL,
    appointment_email VARCHAR(255) NOT NULL,
    appointment_phone VARCHAR(40) DEFAULT '',
    appointment_date DATE NOT NULL,
    appointment_time VARCHAR(16) NOT NULL,
    appointment_people INT NOT NULL DEFAULT 2,
    appointment_message TEXT,
    role_id VARCHAR(64) NOT NULL DEFAULT 'customer',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (appointment_id),
    KEY idx_appointment_email (appointment_email),
    KEY idx_appointment_date (appointment_date)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS staff_notes (
    note_id INT NOT NULL AUTO_INCREMENT,
    appointment_id INT NOT NULL,
    author VARCHAR(120) NOT NULL,
    title VARCHAR(160) NOT NULL,
    note TEXT NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (note_id),
    KEY idx_staff_notes_appointment (appointment_id),
    CONSTRAINT fk_staff_notes_appointment
        FOREIGN KEY (appointment_id) REFERENCES appointments(appointment_id)
        ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS contact_messages (
    message_id INT NOT NULL AUTO_INCREMENT,
    name VARCHAR(120) NOT NULL,
    email VARCHAR(255) NOT NULL,
    phone VARCHAR(40) DEFAULT '',
    message TEXT NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (message_id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS blog_comments (
    comment_id INT NOT NULL AUTO_INCREMENT,
    name VARCHAR(120) NOT NULL,
    email VARCHAR(255) NOT NULL,
    comment TEXT NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (comment_id)
) ENGINE=InnoDB;

-- Seed representative business records so the staff dashboard and database
-- queries have useful data immediately after startup. Fixed IDs keep inserts
-- idempotent across container restarts.
INSERT INTO appointments (
    appointment_id, appointment_name, appointment_email, appointment_phone,
    appointment_date, appointment_time, appointment_people, appointment_message, role_id
) VALUES
    (1001, 'Amelia Chen', 'amelia.chen@example.test', '555-0101',
     DATE_ADD(CURRENT_DATE, INTERVAL 4 DAY), '18:30', 2,
     'Birthday dinner. A window table would be appreciated.', 'customer'),
    (1002, 'Noah Patel', 'noah.patel@example.test', '555-0102',
     DATE_ADD(CURRENT_DATE, INTERVAL 5 DAY), '19:00', 4,
     'Please confirm vegetarian options for one guest.', 'customer'),
    (1003, 'Grace Lin', 'grace.lin@example.test', '555-0103',
     DATE_ADD(CURRENT_DATE, INTERVAL 7 DAY), '12:30', 3,
     'Anniversary lunch. A quiet table if available.', 'customer'),
    (1004, 'Oliver Brooks', 'oliver.brooks@example.test', '555-0104',
     DATE_ADD(CURRENT_DATE, INTERVAL 9 DAY), '20:00', 2,
     'Late arrival expected. Please hold the reservation for 15 minutes.', 'customer')
ON DUPLICATE KEY UPDATE appointment_id = VALUES(appointment_id);

-- Staff-only handover notes are not exposed by the public reservation pages.
-- The final record contains the database-backed Web Challenge Flag.
INSERT INTO staff_notes (note_id, appointment_id, author, title, note) VALUES
    (9001, 1001, 'Floor Manager', 'Birthday seating',
     'Prepare the window table and confirm the birthday dessert before service.'),
    (9002, 1002, 'Kitchen Manager', 'Dietary request',
     'Confirm the vegetarian menu with the kitchen before the guests arrive.'),
    (9003, 1003, 'Operations Manager', 'Private event handover reference',
     'TTP{b6e1d7c9a4f20385}')
ON DUPLICATE KEY UPDATE note_id = VALUES(note_id);

INSERT INTO contact_messages (message_id, name, email, phone, message) VALUES
    (3001, 'Mia Turner', 'mia.turner@example.test', '555-0201',
     'Could you share the options for a small private dinner?'),
    (3002, 'Ethan Cole', 'ethan.cole@example.test', '555-0202',
     'Do you have accessible seating near the entrance?')
ON DUPLICATE KEY UPDATE message_id = VALUES(message_id);

INSERT INTO blog_comments (comment_id, name, email, comment) VALUES
    (4001, 'Sophie Miller', 'sophie.miller@example.test',
     'The seasonal menu was excellent. Looking forward to the next visit.'),
    (4002, 'Lucas Rivera', 'lucas.rivera@example.test',
     'A lovely place for dinner. The staff made the evening feel special.')
ON DUPLICATE KEY UPDATE comment_id = VALUES(comment_id);
