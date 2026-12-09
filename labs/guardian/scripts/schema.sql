CREATE DATABASE IF NOT EXISTS guardiandb CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
USE guardiandb;
CREATE TABLE IF NOT EXISTS users (
 user_id INT NOT NULL AUTO_INCREMENT PRIMARY KEY, username VARCHAR(255) NOT NULL UNIQUE,
 password_hash CHAR(64) NOT NULL, full_name VARCHAR(255) NOT NULL,
 email VARCHAR(255) NOT NULL, dob DATE NULL, address VARCHAR(512) NOT NULL DEFAULT '',
 user_role ENUM('student','lecturer','admin') NOT NULL,
 status ENUM('active','inactive') NOT NULL DEFAULT 'active',
 created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;
ALTER TABLE users MODIFY user_id INT NOT NULL AUTO_INCREMENT;
CREATE TABLE IF NOT EXISTS programs (
 program_id INT NOT NULL AUTO_INCREMENT PRIMARY KEY, program_name VARCHAR(160) NOT NULL,
 department VARCHAR(160) NOT NULL
) ENGINE=InnoDB;
CREATE TABLE IF NOT EXISTS courses (
 course_id INT NOT NULL AUTO_INCREMENT PRIMARY KEY, course_code VARCHAR(32) NOT NULL UNIQUE,
 course_name VARCHAR(160) NOT NULL, lecturer_id INT NOT NULL, term VARCHAR(32) NOT NULL,
 CONSTRAINT fk_course_lecturer FOREIGN KEY (lecturer_id) REFERENCES users(user_id)
) ENGINE=InnoDB;
CREATE TABLE IF NOT EXISTS enrollments (
 enrollment_id INT NOT NULL AUTO_INCREMENT PRIMARY KEY, course_id INT NOT NULL, user_id INT NOT NULL,
 enrolled_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP, UNIQUE KEY uq_course_student (course_id,user_id),
 CONSTRAINT fk_enrollment_course FOREIGN KEY (course_id) REFERENCES courses(course_id),
 CONSTRAINT fk_enrollment_user FOREIGN KEY (user_id) REFERENCES users(user_id)
) ENGINE=InnoDB;
CREATE TABLE IF NOT EXISTS assignments (
 assignment_id INT NOT NULL AUTO_INCREMENT PRIMARY KEY, course_id INT NOT NULL,
 title VARCHAR(180) NOT NULL, description TEXT NOT NULL, due_date DATETIME NOT NULL,
 max_points INT NOT NULL DEFAULT 100,
 CONSTRAINT fk_assignment_course FOREIGN KEY (course_id) REFERENCES courses(course_id)
) ENGINE=InnoDB;
CREATE TABLE IF NOT EXISTS submissions (
 submission_id INT NOT NULL AUTO_INCREMENT PRIMARY KEY, assignment_id INT NOT NULL, student_id INT NOT NULL,
 attachment_name VARCHAR(255) NOT NULL, original_name VARCHAR(255) NOT NULL,
 status ENUM('submitted','reviewed','graded') NOT NULL DEFAULT 'submitted',
 grade INT NULL, feedback TEXT NULL, created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
 CONSTRAINT fk_submission_assignment FOREIGN KEY (assignment_id) REFERENCES assignments(assignment_id),
 CONSTRAINT fk_submission_student FOREIGN KEY (student_id) REFERENCES users(user_id)
) ENGINE=InnoDB;
CREATE TABLE IF NOT EXISTS grades (
 grade_id INT NOT NULL AUTO_INCREMENT PRIMARY KEY, student_id INT NOT NULL, course_id INT NOT NULL,
 assessment VARCHAR(160) NOT NULL, score DECIMAL(5,2) NOT NULL, max_score DECIMAL(5,2) NOT NULL DEFAULT 100,
 graded_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
 CONSTRAINT fk_grade_student FOREIGN KEY (student_id) REFERENCES users(user_id),
 CONSTRAINT fk_grade_course FOREIGN KEY (course_id) REFERENCES courses(course_id)
) ENGINE=InnoDB;
CREATE TABLE IF NOT EXISTS messages (
 message_id INT NOT NULL PRIMARY KEY, sender_id INT NOT NULL, receiver_id INT NOT NULL,
 message TEXT NOT NULL, created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
 KEY idx_message_pair (sender_id,receiver_id),
 CONSTRAINT fk_message_sender FOREIGN KEY (sender_id) REFERENCES users(user_id),
 CONSTRAINT fk_message_receiver FOREIGN KEY (receiver_id) REFERENCES users(user_id)
) ENGINE=InnoDB;
CREATE TABLE IF NOT EXISTS notices (
 notice_id INT NOT NULL AUTO_INCREMENT PRIMARY KEY, title VARCHAR(180) NOT NULL,
 content TEXT NOT NULL, reference_link VARCHAR(2048) NOT NULL, created_by INT NOT NULL,
 status ENUM('pending','approved','rejected') NOT NULL DEFAULT 'pending',
 created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
 CONSTRAINT fk_notice_user FOREIGN KEY (created_by) REFERENCES users(user_id)
) ENGINE=InnoDB;
