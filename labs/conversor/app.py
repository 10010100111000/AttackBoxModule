from __future__ import annotations

import hashlib
import os
import re
import secrets
import sqlite3
import uuid
from pathlib import Path

from flask import Flask, abort, redirect, render_template, request, send_from_directory, session, url_for

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = Path("/var/www/conversor.htb/instance/users.db")
UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

app = Flask(__name__)
# The upstream application used a static Flask secret. Keep the observable
# session behavior instead of introducing a different authentication model.
app.secret_key = "Changemeplease"


def connect_db() -> sqlite3.Connection:
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_schema() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with connect_db() as connection:
        connection.execute(
            """CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE,
                password TEXT
            )"""
        )
        connection.execute(
            """CREATE TABLE IF NOT EXISTS files (
                id TEXT PRIMARY KEY,
                user_id INTEGER,
                filename TEXT,
                FOREIGN KEY(user_id) REFERENCES users(id)
            )"""
        )


initialize_schema()


@app.get("/")
def index():
    if "user_id" not in session:
        return redirect(url_for("login"))
    with connect_db() as connection:
        saved = connection.execute(
            "SELECT * FROM files WHERE user_id = ? ORDER BY rowid DESC",
            (session["user_id"],),
        ).fetchall()
        # The real hourly cleanup job removes generated HTML after 60 minutes.
        # Never show the user dead report links; also clear expired SQLite rows.
        files = []
        for file in saved:
            if (UPLOAD_DIR / file["filename"]).is_file():
                files.append(file)
            else:
                connection.execute(
                    "DELETE FROM files WHERE id = ? AND user_id = ?",
                    (file["id"], session["user_id"]),
                )
    if "report_delete_token" not in session:
        session["report_delete_token"] = secrets.token_hex(16)
    return render_template(
        "index.html", files=files, username=session.get("username"),
        delete_token=session["report_delete_token"],
        deleted=request.args.get("deleted") == "1",
    )


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "")
        password = hashlib.md5(request.form.get("password", "").encode()).hexdigest()
        try:
            with connect_db() as connection:
                connection.execute(
                    "INSERT INTO users (username, password) VALUES (?, ?)",
                    (username, password),
                )
            return redirect(url_for("login"))
        except sqlite3.IntegrityError:
            return "Username already exists", 409
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "")
        password = hashlib.md5(request.form.get("password", "").encode()).hexdigest()
        with connect_db() as connection:
            user = connection.execute(
                "SELECT * FROM users WHERE username = ? AND password = ?",
                (username, password),
            ).fetchone()
        if user:
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            return redirect(url_for("index"))
        return "Invalid credentials", 401
    return render_template("login.html")


@app.get("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.get("/about")
def about():
    return render_template("about.html")


@app.get("/source_code.tar.gz")
def source_archive():
    return send_from_directory(BASE_DIR, "source_code.tar.gz", as_attachment=True)


@app.post("/convert")
def convert():
    if "user_id" not in session:
        return redirect(url_for("login"))

    xml_file = request.files["xml_file"]
    xslt_file = request.files["xslt_file"]

    # These joins intentionally preserve the original upload behavior:
    # an absolute client filename replaces UPLOAD_DIR, and traversal segments
    # are not normalized before FileStorage.save() opens the destination.
    xml_path = os.path.join(str(UPLOAD_DIR), xml_file.filename)
    xslt_path = os.path.join(str(UPLOAD_DIR), xslt_file.filename)
    xml_file.save(xml_path)
    xslt_file.save(xslt_path)

    try:
        from lxml import etree

        xml_parser = etree.XMLParser(
            resolve_entities=False,
            no_network=True,
            dtd_validation=False,
            load_dtd=False,
        )
        xml_tree = etree.parse(xml_path, xml_parser)

        # The stylesheet parser deliberately uses libxml2/lxml defaults, as
        # in the original application. libxslt's EXSLT document extension is
        # therefore available to a user-supplied stylesheet.
        xslt_tree = etree.parse(xslt_path)
        transform = etree.XSLT(xslt_tree)
        rendered = str(transform(xml_tree))

        file_id = str(uuid.uuid4())
        output_name = f"{file_id}.html"
        (UPLOAD_DIR / output_name).write_text(rendered, encoding="utf-8")
        with connect_db() as connection:
            connection.execute(
                "INSERT INTO files (id, user_id, filename) VALUES (?, ?, ?)",
                (file_id, session["user_id"], output_name),
            )
        return redirect(url_for("index"))
    except Exception as error:
        return f"Error: {error}", 400


@app.get("/download/<file_id>")
def download_file(file_id: str):
    if "user_id" not in session:
        return redirect(url_for("login"))
    with connect_db() as connection:
        record = connection.execute(
            "SELECT filename FROM files WHERE id = ? AND user_id = ?",
            (file_id, session["user_id"]),
        ).fetchone()
    if not record or not re.fullmatch(r"[0-9a-f-]{36}\.html", record["filename"]):
        abort(404)
    if not (UPLOAD_DIR / record["filename"]).is_file():
        abort(404)
    return send_from_directory(
        UPLOAD_DIR, record["filename"], as_attachment=True,
        download_name="nmap-report-" + file_id + ".html",
    )


@app.post("/delete/<file_id>")
def delete_file(file_id: str):
    if "user_id" not in session:
        return redirect(url_for("login"))
    sent = request.form.get("report_delete_token", "")
    expected = session.get("report_delete_token", "")
    if not sent or not expected or not secrets.compare_digest(sent, expected):
        abort(403)
    with connect_db() as connection:
        record = connection.execute(
            "SELECT filename FROM files WHERE id = ? AND user_id = ?",
            (file_id, session["user_id"]),
        ).fetchone()
        if not record or record["filename"] != file_id + ".html":
            abort(404)
        connection.execute(
            "DELETE FROM files WHERE id = ? AND user_id = ?",
            (file_id, session["user_id"]),
        )
    (UPLOAD_DIR / record["filename"]).unlink(missing_ok=True)
    return redirect(url_for("index", deleted="1"), code=303)


@app.get("/view/<file_id>")
def view_file(file_id: str):
    if "user_id" not in session:
        return redirect(url_for("login"))
    with connect_db() as connection:
        record = connection.execute(
            "SELECT * FROM files WHERE id = ? AND user_id = ?",
            (file_id, session["user_id"]),
        ).fetchone()
    if not record:
        return "File not found", 404
    return send_from_directory(UPLOAD_DIR, record["filename"])


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
