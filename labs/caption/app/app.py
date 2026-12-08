import os
import sqlite3
from datetime import datetime, timedelta, timezone
from functools import wraps
from urllib.parse import urlparse

import jwt
import requests
from flask import Flask, Response, abort, flash, g, jsonify, make_response, redirect, render_template, request, url_for

DB_PATH = os.environ.get("CAPTION_DB", "/var/lib/caption/portal.db")
JWT_SECRET = os.environ.get("CAPTION_JWT_SECRET", "caption-development-secret")
COOKIE_NAME = "session"

ACCOUNTS = {
    "margo": {"password": os.environ.get("CAPTION_MARGO_PASSWORD", ""), "role": "operator", "name": "Margo Silva"},
    "admin": {"password": os.environ.get("CAPTION_ADMIN_PASSWORD", ""), "role": "supervisor", "name": "Network Administrator"},
}

app = Flask(__name__, template_folder="templates", static_folder="static")
app.config["SECRET_KEY"] = JWT_SECRET
# Keep Flask's flash-message session separate from the deliberately readable
# JWT authentication cookie named "session". Otherwise a flash response
# overwrites the JWT and the next authenticated request is logged out.
app.config["SESSION_COOKIE_NAME"] = "caption_flash"
app.config["MAX_CONTENT_LENGTH"] = 1024 * 1024


def get_db():
    if "db" not in g:
        conn = sqlite3.connect(DB_PATH, timeout=5)
        conn.row_factory = sqlite3.Row
        g.db = conn
    return g.db


@app.teardown_appcontext
def close_db(_error=None):
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()


def issue_session(username):
    expires = datetime.now(timezone.utc) + timedelta(hours=8)
    token = jwt.encode({"username": username, "exp": expires}, JWT_SECRET, algorithm="HS256")
    return token, expires


def current_user():
    if "current_user" in g:
        return g.current_user
    g.current_user = None
    token = request.cookies.get(COOKIE_NAME)
    if not token:
        return None
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
    except jwt.PyJWTError:
        return None
    username = payload.get("username")
    account = ACCOUNTS.get(username)
    if account:
        g.current_user = {
            "username": username,
            "display_name": account["name"],
            "role": account["role"],
        }
    return g.current_user


@app.context_processor
def inject_template_context():
    return {"current_user": current_user(), "current_year": datetime.now(timezone.utc).year}


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not current_user():
            return redirect(url_for("login", next=request.full_path.rstrip("?")))
        return view(*args, **kwargs)
    return wrapped


def supervisor_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        user = current_user()
        if not user:
            return redirect(url_for("login", next=request.path))
        if user["role"] != "supervisor":
            return redirect(url_for("home", err="role_error"))
        return view(*args, **kwargs)
    return wrapped


def safe_local_next(value):
    if not value:
        return url_for("home")
    parsed = urlparse(value)
    if parsed.scheme or parsed.netloc or not value.startswith("/") or value.startswith("//"):
        return url_for("home")
    return value


@app.get("/healthz")
def healthz():
    try:
        get_db().execute("SELECT 1").fetchone()
    except sqlite3.Error:
        return jsonify(status="degraded"), 503
    return jsonify(status="ok", service="caption-portal")


@app.get("/")
def index():
    return redirect(url_for("home") if current_user() else url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        account = ACCOUNTS.get(username)
        if account and password == account["password"]:
            token, expires = issue_session(username)
            response = make_response(redirect(safe_local_next(request.form.get("next"))))
            # Deliberately readable by JavaScript for the cross-user XSS lesson.
            response.set_cookie(COOKIE_NAME, token, expires=expires, httponly=False, secure=False, samesite="Lax", path="/")
            return response
        flash("The username or password was not accepted.", "danger")
    return render_template("login.html", next_url=request.args.get("next", ""))


@app.get("/logout")
def logout():
    response = make_response(redirect(url_for("login")))
    response.delete_cookie(COOKIE_NAME, path="/")
    return response


@app.get("/home")
@login_required
def home():
    db = get_db()
    user = current_user()
    counts = {
        "firewalls": db.execute("SELECT COUNT(*) FROM firewalls").fetchone()[0],
        "routers": db.execute("SELECT COUNT(*) FROM routers").fetchone()[0],
        "tickets": db.execute("SELECT COUNT(*) FROM support_tickets WHERE username = ?", (user["username"],)).fetchone()[0],
    }
    recent = db.execute(
        "SELECT id, subject, status, created_at FROM support_tickets WHERE username = ? ORDER BY id DESC LIMIT 5",
        (user["username"],),
    ).fetchall()
    return render_template("home.html", counts=counts, recent_tickets=recent)


@app.get("/firewalls")
@login_required
def firewalls():
    db = get_db()
    site = request.args.get("site", "").strip()
    sql = "SELECT id, hostname, site, model, firmware, status, policy_count, last_checkin FROM firewalls"
    params = []
    if site:
        sql += " WHERE site = ?"
        params.append(site)
    sql += " ORDER BY site, hostname"
    rows = db.execute(sql, params).fetchall()
    sites = db.execute("SELECT DISTINCT site FROM firewalls ORDER BY site").fetchall()
    # The unkeyed forwarding header is intentionally reflected into an HTML attribute.
    x_forwarded_host = request.headers.get("X-Forwarded-Host", "http://internal-proxy.local")
    return render_template(
        "firewalls.html",
        firewalls=rows,
        sites=sites,
        selected_site=site,
        x_forwarded_host=x_forwarded_host,
    )


@app.get("/routers")
@login_required
def routers():
    db = get_db()
    search = request.args.get("q", "").strip()
    sql = "SELECT hostname, site, model, status, uptime, last_checkin FROM routers"
    params = []
    if search:
        sql += " WHERE hostname LIKE ? OR site LIKE ? OR model LIKE ?"
        term = "%" + search + "%"
        params = [term, term, term]
    sql += " ORDER BY site, hostname"
    rows = db.execute(sql, params).fetchall()
    return render_template("routers.html", routers=rows, search=search)


@app.route("/support", methods=["GET", "POST"])
@login_required
def support():
    db = get_db()
    user = current_user()
    if request.method == "POST":
        subject = request.form.get("subject", "").strip()
        message = request.form.get("message", "").strip()
        if not subject or not message:
            flash("Please provide both a subject and a message.", "warning")
        else:
            cursor = db.execute(
                "INSERT INTO support_tickets (username, subject, message, status, created_at) VALUES (?, ?, ?, 'open', ?)",
                (user["username"], subject[:120], message[:4000], datetime.now(timezone.utc).isoformat(timespec="seconds")),
            )
            db.commit()
            flash("Your support request has been recorded.", "success")
            return redirect(url_for("support_ticket", ticket_id=cursor.lastrowid))
    tickets = db.execute(
        "SELECT id, subject, status, created_at FROM support_tickets WHERE username = ? ORDER BY id DESC LIMIT 20",
        (user["username"],),
    ).fetchall()
    return render_template("support.html", tickets=tickets)


@app.get("/support/tickets/<int:ticket_id>")
@login_required
def support_ticket(ticket_id):
    row = get_db().execute(
        "SELECT id, subject, message, status, created_at FROM support_tickets WHERE id = ? AND username = ?",
        (ticket_id, current_user()["username"]),
    ).fetchone()
    if not row:
        abort(404)
    return render_template("support_ticket.html", ticket=row)


@app.get("/admin/audit")
@supervisor_required
def admin_audit():
    events = get_db().execute(
        "SELECT created_at, actor, action, object_name, details FROM audit_events ORDER BY id DESC"
    ).fetchall()
    return render_template("admin_audit.html", events=events)


@app.get("/logs")
@supervisor_required
def logs():
    return render_template("logs.html")


@app.get("/download")
@supervisor_required
def download():
    # The application fetches a caller-supplied URL; this is the intended SSRF boundary.
    target = request.args.get("url", "").strip()
    if not target:
        abort(400)
    try:
        upstream = requests.get(target, timeout=8)
    except requests.RequestException as exc:
        return Response("Internal fetch failed: " + str(exc), status=502, mimetype="text/plain")
    return Response(
        upstream.content,
        status=upstream.status_code,
        content_type=upstream.headers.get("Content-Type", "application/octet-stream"),
    )


@app.errorhandler(403)
def forbidden(_error):
    return render_template("error.html", code=403, message="This area is restricted."), 403


@app.errorhandler(404)
def not_found(_error):
    return render_template("error.html", code=404, message="The requested page was not found."), 404


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8000, threaded=True)
