from __future__ import annotations

import json
from pathlib import Path
from urllib.parse import unquote, urlparse

import pymysql
from passlib.hash import sha512_crypt

SEEDS = Path("/opt/socket-agile/seeds")
FLAGS = Path("/opt/socket-agile/flags")


def connection_from_config(path: str):
    config = json.loads(Path(path).read_text(encoding="utf-8"))
    parsed = urlparse(config["SQL_URI"])
    return pymysql.connect(
        host=parsed.hostname or "127.0.0.1",
        port=parsed.port or 3306,
        user=unquote(parsed.username or ""),
        password=unquote(parsed.password or ""),
        database=parsed.path.lstrip("/"),
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=True,
    )


def ensure_schema(connection) -> None:
    with connection.cursor() as cursor:
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(80) NOT NULL UNIQUE,
                hashed_password VARCHAR(255) NOT NULL,
                created_date TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS passwords (
                id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
                created_date TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                last_updated_data TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
                    ON UPDATE CURRENT_TIMESTAMP,
                url VARCHAR(256) NOT NULL,
                username VARCHAR(256) NOT NULL,
                password VARCHAR(256) NOT NULL,
                user_id INT NOT NULL,
                INDEX idx_passwords_user (user_id),
                CONSTRAINT fk_password_user FOREIGN KEY (user_id) REFERENCES users(id)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            """
        )


def seed_public() -> None:
    qa_password = (SEEDS / "qa_password.txt").read_text(encoding="utf-8").strip()
    corum_password = (SEEDS / "corum_password.txt").read_text(encoding="utf-8").strip()
    web_flag = (FLAGS / "web.txt").read_text(encoding="utf-8").strip()

    connection = connection_from_config("/app/config_prod.json")
    try:
        ensure_schema(connection)
        with connection.cursor() as cursor:
            users = [
                (1, "qa", sha512_crypt.hash(qa_password, rounds=200000)),
                (2, "corum", sha512_crypt.hash(corum_password, rounds=200000)),
            ]
            cursor.executemany(
                "INSERT IGNORE INTO users (id, username, hashed_password) VALUES (%s, %s, %s)",
                users,
            )
            cursor.execute(
                """
                INSERT IGNORE INTO passwords (id, url, username, password, user_id)
                VALUES (1, 'QReader QA', 'qa', %s, 1)
                """,
                (qa_password,),
            )
            cursor.execute(
                """
                INSERT IGNORE INTO passwords (id, url, username, password, user_id)
                VALUES (2, 'Agile SSH', 'corum', %s, 2)
                """,
                (corum_password,),
            )
            cursor.execute(
                """
                INSERT IGNORE INTO passwords (id, url, username, password, user_id)
                VALUES (3, 'Operations handover', 'web-flag', %s, 2)
                """,
                (web_flag,),
            )
    finally:
        connection.close()


def seed_test() -> None:
    test_password = (SEEDS / "test_edwards_password.txt").read_text(encoding="utf-8").strip()
    edwards_password = (SEEDS / "edwards_password.txt").read_text(encoding="utf-8").strip()

    connection = connection_from_config("/app/config_test.json")
    try:
        ensure_schema(connection)
        with connection.cursor() as cursor:
            cursor.execute(
                "INSERT IGNORE INTO users (id, username, hashed_password) VALUES (1, 'edwards', %s)",
                (sha512_crypt.hash(test_password, rounds=200000),),
            )
            cursor.execute(
                """
                INSERT IGNORE INTO passwords (id, url, username, password, user_id)
                VALUES (1, 'Agile', 'edwards', %s, 1)
                """,
                (edwards_password,),
            )
    finally:
        connection.close()


if __name__ == "__main__":
    seed_public()
    seed_test()
    print("Superpass production and test databases seeded.")
