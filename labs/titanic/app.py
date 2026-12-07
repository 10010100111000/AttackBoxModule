from __future__ import annotations
import json
import os
import re
from datetime import date
from pathlib import Path
from uuid import uuid4
from flask import Flask, jsonify, redirect, render_template, request, send_file, url_for

app = Flask(__name__)
BASE_DIR = Path(__file__).resolve().parent
TICKETS_DIR = BASE_DIR / "tickets"
TICKETS_DIR.mkdir(parents=True, exist_ok=True)

@app.get("/")
def index():
    return render_template("index.html")

@app.post("/book")
def book():
    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip()
    phone = request.form.get("phone", "").strip()
    departure_date = request.form.get("date", "").strip()
    cabin = request.form.get("cabin", "Standard").strip()
    if not name or len(name) > 80:
        return render_template("index.html", error="Please enter a valid passenger name."), 400
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        return render_template("index.html", error="Please enter a valid email address."), 400
    if not re.fullmatch(r"[+0-9() .-]{7,24}", phone):
        return render_template("index.html", error="Please enter a valid contact number."), 400
    try:
        date.fromisoformat(departure_date)
    except ValueError:
        return render_template("index.html", error="Please choose a valid departure date."), 400
    if cabin not in {"Standard", "Ocean View", "Suite"}:
        return render_template("index.html", error="Please choose an available cabin."), 400
    filename = f"{uuid4()}.json"
    ticket = {"name": name, "email": email, "phone": phone, "date": departure_date, "cabin": cabin}
    (TICKETS_DIR / filename).write_text(json.dumps(ticket, indent=2) + "\n", encoding="utf-8")
    return redirect(url_for("download_ticket", ticket=filename), code=302)

@app.get("/download")
def download_ticket():
    ticket = request.args.get("ticket")
    if not ticket:
        return jsonify({"error": "Ticket parameter is required"}), 400
    # Intentionally retains the original path-join behavior for the training target.
    json_filepath = os.path.join(str(TICKETS_DIR), ticket)
    if os.path.exists(json_filepath):
        return send_file(json_filepath, as_attachment=True, download_name=ticket)
    return jsonify({"error": "Ticket not found"}), 404

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
