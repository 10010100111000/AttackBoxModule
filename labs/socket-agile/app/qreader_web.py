from __future__ import annotations

import io
import sqlite3
from pathlib import Path

import qrcode
from flask import Flask, flash, redirect, render_template, request, send_file, url_for
from PIL import Image
from pyzbar.pyzbar import decode

BASE = Path(__file__).resolve().parent
REPORT_DB = Path("/var/lib/qreader-web/reports.db")

app = Flask(__name__, template_folder=str(BASE / "templates"), static_folder=str(BASE / "static"))
app.secret_key = "qreader-public-site-session-key"


def init_reports() -> None:
    REPORT_DB.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(REPORT_DB) as db:
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                subject TEXT NOT NULL,
                details TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )


@app.get("/")
def index():
    return render_template("index.html", result=None)


@app.get("/healthz")
def healthz():
    return "ok", 200


@app.post("/embed")
def embed():
    value = request.form.get("text", "").strip()
    if not value or len(value) > 512:
        flash("Enter text between 1 and 512 characters.", "error")
        return redirect(url_for("index"))

    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(value)
    qr.make(fit=True)
    image = qr.make_image(fill_color="black", back_color="white")
    output = io.BytesIO()
    image.save(output, format="PNG")
    output.seek(0)
    return send_file(output, mimetype="image/png", download_name="qreader.png")


@app.route("/reader", methods=["GET", "POST"])
def reader():
    if request.method == "GET":
        return render_template("reader.html", result=None)

    upload = request.files.get("file") or request.files.get("image")
    if upload is None or not upload.filename:
        flash("Choose a PNG or JPEG image first.", "error")
        return redirect(url_for("reader"))

    try:
        image = Image.open(upload.stream).convert("RGB")
        decoded = [item.data.decode("utf-8", errors="replace") for item in decode(image)]
    except Exception:
        flash("The uploaded image could not be decoded.", "error")
        return redirect(url_for("reader"))

    return render_template("reader.html", result=decoded)


@app.route("/report", methods=["GET", "POST"])
def report():
    init_reports()
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        subject = request.form.get("subject", "").strip()
        details = request.form.get("details", "").strip()
        if not name or not email or not subject or not details or len(details) > 2000:
            flash("Complete all fields. Report details must be under 2,000 characters.", "error")
            return redirect(url_for("report"))

        with sqlite3.connect(REPORT_DB) as db:
            db.execute(
                "INSERT INTO reports (name, email, subject, details) VALUES (?, ?, ?, ?)",
                (name, email, subject, details),
            )
        flash("Your report has been queued for review.", "success")
        return redirect(url_for("report"))

    return render_template("report.html")


init_reports()
