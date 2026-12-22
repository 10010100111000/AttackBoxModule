import os
import sqlite3

DB_PATH = os.environ.get("PC_DB_PATH", "/opt/app/sqlite.db")

SEED_ACCOUNTS = [
    ("admin", "admin"),
    ("sau", "HereIsYourPassWord1431"),
]

SEED_MESSAGES = [
    (1, "admin", "The admin is working hard to fix the issues."),
    (2, "sau", "Personal cloud workspace ready. Check local services for downloads."),
]


def init_db(db_path: str = DB_PATH) -> None:
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = sqlite3.connect(db_path)
    try:
        cur = conn.cursor()
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS "accounts" (
                username TEXT UNIQUE,
                password TEXT
            )
            """
        )
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS messages (
                id INT UNIQUE,
                username TEXT UNIQUE,
                message TEXT
            )
            """
        )
        for username, password in SEED_ACCOUNTS:
            cur.execute(
                "INSERT OR IGNORE INTO accounts (username, password) VALUES (?, ?)",
                (username, password),
            )
        for msg_id, username, message in SEED_MESSAGES:
            cur.execute(
                "INSERT OR IGNORE INTO messages (id, username, message) VALUES (?, ?, ?)",
                (msg_id, username, message),
            )
        conn.commit()
    finally:
        conn.close()


if __name__ == "__main__":
    init_db()
