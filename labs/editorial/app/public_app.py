"""Public publishing site: an intentionally vulnerable SSRF cover preview."""
from __future__ import annotations
import uuid
import re
import sqlite3
from datetime import datetime, timezone
import urllib.parse
import urllib.request
from pathlib import Path
from flask import Flask, request, render_template, Response, redirect, url_for

app = Flask(__name__, template_folder="/opt/editorial/templates", static_folder="/opt/editorial/static")
app.config["MAX_CONTENT_LENGTH"] = 1024 * 1024
UPLOADS = Path("/var/www/editorial/uploads")
FALLBACK = "/static/cover-placeholder.svg"

@app.get("/")
def home():
    query = request.args.get("q", "").strip()
    search_notice = "Search is not available in this preview." if query else None
    return render_template("home.html", search_notice=search_notice, newsletter_notice=None)


@app.post("/newsletter")
def newsletter():
    # The original site displayed a newsletter form but did not actually
    # process subscriptions. Keep the visible interaction safe and explicit.
    return render_template(
        "home.html",
        search_notice=None,
        newsletter_notice="Newsletter delivery is not connected in this training copy."
    )

@app.get("/about")
def about():
    return render_template("about.html")

# Stored outside /static and Nginx's upload alias. This is a real local
# submission register for each isolated training instance, not a mock success.
SUBMISSIONS_DB = Path("/var/lib/editorial/submissions.sqlite3")


def open_submission_db():
    connection = sqlite3.connect(str(SUBMISSIONS_DB), timeout=5)
    connection.row_factory = sqlite3.Row
    connection.execute("""
        CREATE TABLE IF NOT EXISTS submissions (
            receipt TEXT PRIMARY KEY,
            bookname TEXT NOT NULL,
            description TEXT NOT NULL,
            motivation TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT NOT NULL,
            cover_path TEXT NOT NULL,
            state TEXT NOT NULL,
            received_at TEXT NOT NULL
        )
    """)
    connection.commit()
    return connection


@app.route("/upload", methods=["GET", "POST"])
def upload():
    if request.method == "GET":
        return render_template("upload.html", error=None, values={})

    bookname = request.form.get("bookname", "").strip()
    description = request.form.get("description", "").strip()
    motivation = request.form.get("why", "").strip()
    email = request.form.get("email", "").strip()
    phone = request.form.get("phone", "").strip()
    cover_path = request.form.get("cover_path", "").strip()

    if (not 1 <= len(bookname) <= 200 or
        not 5 <= len(description) <= 6000 or
        len(motivation) > 3000 or
        not 3 <= len(email) <= 254 or
        "@" not in email or
        len(phone) > 40):
        return render_template(
            "upload.html",
            error="Please provide a book title, description and valid contact email.",
            values=request.form
        ), 422

    if cover_path:
        # Only previously issued opaque preview IDs can be referenced.
        match = re.fullmatch(r"/static/uploads/([0-9a-f]{32})", cover_path)
        if not match or not (UPLOADS / match.group(1)).is_file():
            values = request.form.to_dict()
            values["cover_path"] = ""
            return render_template(
                "upload.html",
                error="Please preview your cover again before submitting.",
                values=values
            ), 422

    else:
        # A user can submit a selected cover directly without pressing Preview.
        # This normal publishing flow is independent of the intentionally
        # vulnerable server-side URL preview endpoint.
        uploaded = request.files.get("bookfile")
        if uploaded and uploaded.filename:
            raw = uploaded.read(256 * 1024 + 1)
            is_image = raw.startswith(b"\xff\xd8\xff") or raw.startswith(b"\x89PNG\r\n\x1a\n")
            if not raw or len(raw) > 256 * 1024 or not is_image:
                return render_template(
                    "upload.html",
                    error="Cover files must be JPEG or PNG and no larger than 256 KB.",
                    values=request.form
                ), 422
            cover_name = uuid.uuid4().hex
            (UPLOADS / cover_name).write_bytes(raw)
            cover_path = "/static/uploads/" + cover_name

    receipt = uuid.uuid4().hex
    connection = open_submission_db()
    try:
        connection.execute(
            """INSERT INTO submissions
               (receipt, bookname, description, motivation, email, phone,
                cover_path, state, received_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (receipt, bookname, description, motivation, email, phone,
             cover_path, "Received", datetime.now(timezone.utc).isoformat())
        )
        connection.commit()
    finally:
        connection.close()

    return redirect(url_for("submission_status", receipt=receipt), code=303)


@app.get("/submission-status")
def submission_status():
    receipt = request.args.get("receipt", "").strip()
    if not receipt:
        return render_template("submission_status.html", submission=None, receipt="", error=None)
    if not re.fullmatch(r"[0-9a-f]{32}", receipt):
        return render_template(
            "submission_status.html", submission=None, receipt=receipt,
            error="That receipt ID is not valid. Please check it and try again."
        )
    connection = open_submission_db()
    try:
        item = connection.execute(
            "SELECT receipt, bookname, email, state, received_at, cover_path "
            "FROM submissions WHERE receipt = ?", (receipt,)
        ).fetchone()
        submission = dict(item) if item is not None else None
    finally:
        connection.close()
    if submission is None:
        return render_template(
            "submission_status.html", submission=None, receipt=receipt,
            error="We couldn't find a submission with that receipt ID. Check the ID and try again."
        )
    return render_template("submission_status.html", submission=submission, receipt=receipt, error=None)


@app.post("/upload-cover")
def upload_cover():
    address = request.form.get("bookurl", "").strip()
    file = request.files.get("bookfile")
    content = None
    if address:
        parsed = urllib.parse.urlsplit(address)
        if parsed.scheme in ("http", "https"):
            try:
                # Deliberately does not reject loopback/private addresses.
                # This is a REAL outbound HTTP request by the public web service.
                opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
                with opener.open(address, timeout=2.5) as response:
                    content = response.read(256 * 1024 + 1)
            except (OSError, ValueError, TimeoutError):
                pass
    elif file and file.filename:
        content = file.read(256 * 1024 + 1)
        is_image = content.startswith(b"\xff\xd8\xff") or content.startswith(b"\x89PNG\r\n\x1a\n")
        if not is_image:
            content = None
    if not content or len(content) > 256 * 1024:
        return Response(FALLBACK, mimetype="text/plain")
    name = uuid.uuid4().hex
    (UPLOADS / name).write_bytes(content)
    return Response("/static/uploads/" + name, mimetype="text/plain")

@app.get("/healthz")
def health():
    return {"status": "ok"}
