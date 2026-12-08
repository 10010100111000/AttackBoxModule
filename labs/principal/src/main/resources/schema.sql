CREATE TABLE IF NOT EXISTS accounts (
    username VARCHAR(64) PRIMARY KEY,
    password_salt VARCHAR(64) NOT NULL,
    password_hash VARCHAR(128) NOT NULL,
    role VARCHAR(32) NOT NULL
);

CREATE TABLE IF NOT EXISTS employees (
    username VARCHAR(64) PRIMARY KEY,
    display_name VARCHAR(120) NOT NULL,
    email VARCHAR(160) NOT NULL,
    department VARCHAR(80) NOT NULL,
    title VARCHAR(120) NOT NULL,
    location VARCHAR(80) NOT NULL,
    note VARCHAR(500) NOT NULL,
    account_role VARCHAR(64) NOT NULL DEFAULT 'employee'
);

ALTER TABLE employees ADD COLUMN IF NOT EXISTS account_role VARCHAR(64) DEFAULT 'employee' NOT NULL;

CREATE TABLE IF NOT EXISTS announcements (
    id INTEGER PRIMARY KEY,
    title VARCHAR(160) NOT NULL,
    body VARCHAR(1000) NOT NULL,
    published_on DATE NOT NULL
);

CREATE TABLE IF NOT EXISTS security_audit_records (
    id VARCHAR(32) PRIMARY KEY,
    title VARCHAR(160) NOT NULL,
    classification VARCHAR(32) NOT NULL,
    details VARCHAR(1000) NOT NULL,
    status VARCHAR(32) NOT NULL,
    owner VARCHAR(80) NOT NULL
);

CREATE TABLE IF NOT EXISTS application_secrets (
    secret_key VARCHAR(64) PRIMARY KEY,
    secret_value VARCHAR(256) NOT NULL
);
