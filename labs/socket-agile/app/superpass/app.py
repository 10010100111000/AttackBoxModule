from __future__ import annotations

import csv
import datetime
import hashlib
import json
import os
import string
from dataclasses import dataclass
from pathlib import Path
from types import SimpleNamespace
from urllib.parse import unquote, urlparse

import pymysql
from flask import Flask, abort, flash, make_response, redirect, render_template, request, url_for
from flask_login import LoginManager, UserMixin, current_user, login_required, login_user, logout_user
from passlib.hash import sha512_crypt
from werkzeug.debug import DebuggedApplication

SECRET_KEY = "MNOHFl8C4WLc3DQTToeeg8ZT7WpADVhqHHXJ50bPZY6ybYKEr76jNvDfsWD"
app = Flask(
    __name__,
    template_folder=str(Path(__file__).parent / "templates"),
    static_folder=str(Path(__file__).parent / "static"),
)
app.config.update(
    SECRET_KEY=SECRET_KEY,
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    REMEMBER_COOKIE_HTTPONLY=True,
)

CONFIG_PATH = os.environ.get("CONFIG_PATH", "/app/config_prod.json")
with open(CONFIG_PATH, "r", encoding="utf-8") as config_file:
    CONFIG = json.load(config_file)

SQL_URI = CONFIG["SQL_URI"]
parsed_uri = urlparse(SQL_URI)
DB_CONFIG = {
    "host": parsed_uri.hostname or "127.0.0.1",
    "port": parsed_uri.port or 3306,
    "user": unquote(parsed_uri.username or ""),
    "password": unquote(parsed_uri.password or ""),
    "database": parsed_uri.path.lstrip("/"),
    "charset": "utf8mb4",
    "cursorclass": pymysql.cursors.DictCursor,
    "autocommit": True,
}


def connect():
    return pymysql.connect(**DB_CONFIG)


def get_random(chars: int = 20) -> str:
    # Retains the original predictable password-generation routine.
    value = str(datetime.datetime.now()).encode("utf-8") + b"SeCReT?!"
    return hashlib.md5(value).hexdigest()[:chars]


@dataclass
class User(UserMixin):
    id: int
    username: str
    hashed_password: str


login_manager = LoginManager()
login_manager.login_view = "login"
login_manager.init_app(app)


@login_manager.user_loader
def load_user(user_id: str):
    connection = connect()
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT id, username, hashed_password FROM users WHERE id=%s",
                (user_id,),
            )
            row = cursor.fetchone()
    finally:
        connection.close()
    if row is None:
        return None
    return User(int(row["id"]), row["username"], row["hashed_password"])


def get_password_rows(user_id: int):
    connection = connect()
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT id, created_date, last_updated_data, url, username, password, user_id
                FROM passwords
                WHERE user_id=%s
                ORDER BY id
                """,
                (user_id,),
            )
            return cursor.fetchall()
    finally:
        connection.close()


def get_password_row_for_edit(row_id: int, user_id: int):
    connection = connect()
    try:
        with connection.cursor() as cursor:
            # Mirrors the original SQLAlchemy query: the User predicate has no
            # relationship join to Password, so a valid user ID is sufficient.
            cursor.execute(
                """
                SELECT p.id, p.created_date, p.last_updated_data,
                       p.url, p.username, p.password, p.user_id
                FROM passwords AS p, users AS u
                WHERE p.id=%s AND u.id=%s
                LIMIT 1
                """,
                (row_id, user_id),
            )
            return cursor.fetchone()
    finally:
        connection.close()


@app.get("/")
def home():
    return render_template("home.html")


@app.get("/healthz")
def healthz():
    connection = connect()
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
        return "ok", 200
    finally:
        connection.close()


@app.route("/account/register", methods=["GET", "POST"])
def register():
    if request.method == "GET":
        return render_template("register.html")

    username = request.form.get("username", "").strip()
    password = request.form.get("password", "").strip()
    if not username or not password:
        flash("Please fill in username and password.", "error")
        return render_template("register.html", username=username), 400
    if any(character not in string.ascii_letters + string.digits for character in username):
        flash("Please use only letters and numbers in usernames.", "error")
        return render_template("register.html", username=username), 400

    hashed_password = sha512_crypt.hash(password, rounds=200000)
    connection = connect()
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT id FROM users WHERE username=%s", (username,))
            if cursor.fetchone():
                flash("That username is already in use.", "error")
                return render_template("register.html", username=username), 409
            cursor.execute(
                "INSERT INTO users (username, hashed_password) VALUES (%s, %s)",
                (username, hashed_password),
            )
            user_id = cursor.lastrowid
    finally:
        connection.close()

    login_user(User(int(user_id), username, hashed_password), remember=True)
    return redirect(url_for("vault"))


@app.route("/account/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("login.html")

    username = request.form.get("username", "").strip()
    password = request.form.get("password", "").strip()
    connection = connect()
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT id, username, hashed_password FROM users WHERE username=%s",
                (username,),
            )
            row = cursor.fetchone()
    finally:
        connection.close()

    if row is None or not sha512_crypt.verify(password, row["hashed_password"]):
        flash("Login failed. Check your username and password.", "error")
        return render_template("login.html", username=username), 401

    login_user(User(int(row["id"]), row["username"], row["hashed_password"]), remember=True)
    destination = request.args.get("next", "")
    if destination.startswith("/") and not destination.startswith("//"):
        return redirect(destination)
    return redirect(url_for("vault"))


@app.get("/account/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("home"))


@app.get("/vault")
@login_required
def vault():
    passwords = get_password_rows(int(current_user.id))
    return render_template("vault.html", passwords=passwords)


@app.route("/vault/add_row", methods=["GET", "POST"])
@login_required
def add_row():
    if request.method == "GET":
        password = SimpleNamespace(url="", username="", password=get_random(20))
        return render_template("password_edit.html", password=password)

    url = request.form.get("url", "").strip()
    username = request.form.get("username", "").strip()
    password = request.form.get("password", "").strip() or get_random(20)
    if not (url or username):
        flash("Enter a website and username before saving.", "error")
        return redirect(url_for("add_row"))

    connection = connect()
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "INSERT INTO passwords (url, username, password, user_id) VALUES (%s, %s, %s, %s)",
                (url, username, password, int(current_user.id)),
            )
    finally:
        connection.close()
    flash("Password saved to your vault.", "success")
    return redirect(url_for("vault"))


@app.get("/vault/edit_row/<int:row_id>")
@login_required
def edit_row(row_id: int):
    password = get_password_row_for_edit(row_id, int(current_user.id))
    if password is None:
        abort(404)
    return render_template("password_edit.html", password=password)


@app.get("/vault/row/<int:row_id>")
@login_required
def view_row(row_id: int):
    password = get_password_row_for_edit(row_id, int(current_user.id))
    if password is None:
        abort(404)
    return render_template("password_edit.html", password=password, readonly=True)


@app.post("/vault/update/<int:row_id>")
@login_required
def update_row(row_id: int):
    url = request.form.get("url", "").strip()
    username = request.form.get("username", "").strip()
    password = request.form.get("password", "").strip()
    if not (url or username or password):
        abort(400)

    connection = connect()
    try:
        with connection.cursor() as cursor:
            # The original update path is keyed by row ID, not owner ID.
            cursor.execute(
                """
                UPDATE passwords
                SET url=%s, username=%s, password=%s, last_updated_data=CURRENT_TIMESTAMP
                WHERE id=%s
                """,
                (url, username, password, row_id),
            )
    finally:
        connection.close()
    flash("Vault entry updated.", "success")
    return redirect(url_for("vault"))


@app.route("/vault/delete/<int:row_id>", methods=["POST", "DELETE"])
@login_required
def delete_row(row_id: int):
    connection = connect()
    try:
        with connection.cursor() as cursor:
            cursor.execute("DELETE FROM passwords WHERE id=%s", (row_id,))
    finally:
        connection.close()
    flash("Vault entry deleted.", "success")
    return redirect(url_for("vault"))


@app.get("/vault/export")
@login_required
def export_vault():
    passwords = get_password_rows(int(current_user.id))
    if not passwords:
        flash("There are no passwords to export yet.", "info")
        return redirect(url_for("vault"))

    filename = f"{current_user.username}_export_{get_random(10)}.csv"
    output_path = Path("/tmp") / filename
    with output_path.open("w", encoding="utf-8", newline="") as output:
        writer = csv.writer(output)
        writer.writerow(["Site", "Username", "Password"])
        writer.writerows((row["url"], row["username"], row["password"]) for row in passwords)
    return redirect(url_for("download", fn=filename), code=302)


@app.get("/download")
@login_required
def download():
    filename = request.args.get("fn", "")
    if not filename:
        abort(400)
    # The original route joins user input to /tmp without canonical-path checks.
    with open(f"/tmp/{filename}", "rb") as source:
        data = source.read()
    response = make_response(data)
    response.headers["Content-Disposition"] = "attachment; filename=superpass_export.csv"
    response.mimetype = "text/csv"
    return response


if os.environ.get("ENABLE_WERKZEUG_DEBUGGER", "1") == "1":
    app.debug = True
    app.wsgi_app = DebuggedApplication(app.wsgi_app, evalex=True)
