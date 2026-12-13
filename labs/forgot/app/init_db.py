import mysql.connector
from werkzeug.security import generate_password_hash

DB = {"host": "127.0.0.1", "database": "app", "user": "diego", "password": "dCb#1!x0%gjq"}

conn = mysql.connector.connect(**DB)
cur = conn.cursor()
cur.execute("""
CREATE TABLE IF NOT EXISTS users (
    username VARCHAR(80) PRIMARY KEY,
    password VARCHAR(255) NOT NULL,
    role VARCHAR(32) NOT NULL DEFAULT 'user',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB
""")
cur.execute("""
CREATE TABLE IF NOT EXISTS tickets (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(80) NOT NULL,
    subject VARCHAR(180) NOT NULL,
    body TEXT NOT NULL,
    status VARCHAR(32) NOT NULL DEFAULT 'Open',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB
""")
cur.execute("""
CREATE TABLE IF NOT EXISTS admin_tickets (
    id INT AUTO_INCREMENT PRIMARY KEY,
    subject VARCHAR(180) NOT NULL,
    message TEXT NOT NULL,
    internal_note VARCHAR(1024) NOT NULL DEFAULT '',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB
""")
cur.execute("""
CREATE TABLE IF NOT EXISTS forgot (
    token VARCHAR(255) PRIMARY KEY,
    link TEXT NOT NULL,
    nonce VARCHAR(64) NOT NULL,
    username VARCHAR(80) NOT NULL,
    visited TINYINT(1) NOT NULL DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB
""")
cur.execute("""
CREATE TABLE IF NOT EXISTS escalate (
    id INT AUTO_INCREMENT PRIMARY KEY,
    `user` VARCHAR(80) NOT NULL,
    issue TEXT NOT NULL,
    link TEXT NOT NULL,
    reason TEXT NOT NULL,
    visited TINYINT(1) NOT NULL DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB
""")

users = [
    ("admin", "dCvbgFh345_368352c@!", "admin"),
    ("robert-dev-10090", "not-known-to-player", "user"),
]
for username, password, role in users:
    cur.execute(
        "INSERT INTO users(username,password,role) VALUES(%s,%s,%s) "
        "ON DUPLICATE KEY UPDATE username=username",
        (username, generate_password_hash(password), role),
    )

seed_tickets = [
    ("robert-dev-10090", "Unable to export monthly report",
     "The report export fails after the latest maintenance window. Please review.", "Open"),
    ("robert-dev-10090", "Account profile update",
     "I need help updating the contact details associated with my account.", "Open"),
    ("robert-dev-10090", "Dashboard access",
     "The dashboard sometimes redirects me to the sign-in page.", "Pending"),
    ("robert-dev-10090", "Support portal question",
     "Please clarify how long account recovery requests normally take.", "Closed"),
]
for username, subject, body, status in seed_tickets:
    cur.execute(
        "INSERT INTO tickets(username,subject,body,status) "
        "SELECT %s,%s,%s,%s WHERE NOT EXISTS "
        "(SELECT 1 FROM tickets WHERE username=%s AND subject=%s)",
        (username, subject, body, status, username, subject),
    )

web_flag = open("/opt/forgot/seed/web.txt", encoding="utf-8").read().strip()
if not web_flag.startswith("TTP{") or not web_flag.endswith("}"):
    raise SystemExit("Invalid Web Flag seed")

cur.execute(
    "INSERT INTO admin_tickets(subject,message,internal_note) "
    "SELECT %s,%s,%s WHERE NOT EXISTS(SELECT 1 FROM admin_tickets WHERE subject=%s)",
    (
        "Infrastructure access review",
        "Diego's SSH maintenance account: diego / dCb#1!x0%gjq. "
        "Credentials were added to this ticket for the scheduled migration.",
        "Internal migration reference: " + web_flag,
        "Infrastructure access review",
    ),
)
cur.execute(
    "UPDATE admin_tickets SET internal_note=%s "
    "WHERE subject=%s AND internal_note=''",
    ("Internal migration reference: " + web_flag, "Infrastructure access review"),
)
conn.commit()
cur.close()
conn.close()
