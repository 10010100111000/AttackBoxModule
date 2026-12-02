from flask import Flask, abort, make_response, render_template, request, send_file, redirect
from itsdangerous import BadSignature, URLSafeSerializer
import os
import random
import secrets
import sqlite3
import re
from datetime import datetime, timezone

app = Flask(__name__, template_folder=".")
app.secret_key = b"PcBE2u6tBomJmDMwUbRzO18I07A"
serializer = URLSafeSerializer(app.secret_key)

hacking_reports_dir = "/home/dvir/app/hacking_reports"
os.makedirs(hacking_reports_dir, exist_ok=True)


@app.route("/")
def index():
    client_ip = request.remote_addr
    is_admin = client_ip in ["127.0.0.1", "::1"]
    token = "admin" if is_admin else "user"
    serialized_value = serializer.dumps(token)
    response = make_response(render_template("index.html", is_admin=token))
    response.set_cookie("is_admin", serialized_value, httponly=False)
    return response


@app.route("/dashboard", methods=["GET", "POST"])
def admin():
    cookie = request.cookies.get("is_admin")
    try:
        role = serializer.loads(cookie) if cookie else None
    except (BadSignature, TypeError, ValueError):
        role = None
    if role != "admin":
        return abort(401)

    script_output = ""
    if request.method == "POST":
        date = request.form.get("date")
        if date:
            # Intentional reconstruction of the original command-construction flaw.
            script_output = os.popen(f"bash report.sh {date}").read()
    return render_template("dashboard.html", script_output=script_output)


# Normal support requests are stored privately, independently of the
# intentional public User-Agent security-report workflow.
SUPPORT_STATE_DIR = "/home/dvir/app/support_state"
SUPPORT_DB = os.path.join(SUPPORT_STATE_DIR, "requests.sqlite3")


def open_support_db():
    os.makedirs(SUPPORT_STATE_DIR, mode=0o700, exist_ok=True)
    db = sqlite3.connect(SUPPORT_DB, timeout=5)
    db.row_factory = sqlite3.Row
    db.execute("""
        CREATE TABLE IF NOT EXISTS support_requests (
            receipt TEXT PRIMARY KEY,
            first_name TEXT NOT NULL,
            last_name TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT NOT NULL,
            message TEXT NOT NULL,
            state TEXT NOT NULL,
            received_at TEXT NOT NULL
        )
    """)
    db.commit()
    return db


@app.get("/support/status/<receipt>")
def support_status(receipt):
    if not re.fullmatch(r"[0-9a-f]{32}", receipt):
        abort(404)
    with open_support_db() as db:
        ticket = db.execute(
            "SELECT receipt, first_name, last_name, state, received_at, message "
            "FROM support_requests WHERE receipt = ?", (receipt,)
        ).fetchone()
    if ticket is None:
        abort(404)
    return render_template("support_status.html", ticket=dict(ticket))


@app.route("/support", methods=["GET", "POST"])
def support():
    if request.method == "POST":
        message = request.form.get("message", "")
        if ("<" in message and ">" in message) or ("{{" in message and "}}" in message):
            request_info = {
                "Method": request.method,
                "URL": request.url,
                "Headers": format_request_info(dict(request.headers)),
            }
            formatted_request_info = format_request_info(request_info)
            html = render_template("hackattempt.html", request_info=formatted_request_info)
            filename = f"{random.randint(1, 99999999999999999999999)}.html"
            with open(os.path.join(hacking_reports_dir, filename), "w", encoding="utf-8") as html_file:
                html_file.write(html)
            return html
        first = request.form.get("fname", "").strip()
        last = request.form.get("lname", "").strip()
        email = request.form.get("email", "").strip()
        phone = request.form.get("phone", "").strip()
        if (not 1 <= len(first) <= 80 or not 1 <= len(last) <= 80
            or not 5 <= len(message.strip()) <= 4000
            or not 5 <= len(email) <= 190 or "@" not in email
            or not 1 <= len(phone) <= 40):
            return render_template(
                "support.html",
                error="Please provide your name, contact details and a support message.",
                values=request.form,
            ), 422
        receipt = secrets.token_hex(16)
        with open_support_db() as db:
            db.execute(
                "INSERT INTO support_requests "
                "(receipt,first_name,last_name,email,phone,message,state,received_at) "
                "VALUES (?,?,?,?,?,?,?,?)",
                (receipt,first,last,email,phone,message,"Received",
                 datetime.now(timezone.utc).isoformat()),
            )
            db.commit()
        return redirect("/support/status/" + receipt, code=303)
    return render_template("support.html", error=None, values={})



@app.route("/hacking_reports/<int:report_number>")
def hacking_reports(report_number):
    report_file = os.path.join(hacking_reports_dir, f"{report_number}.html")
    if os.path.exists(report_file):
        return send_file(report_file)
    return "Report not found", 404


def format_request_info(info):
    formatted_info = ""
    for key, value in info.items():
        formatted_info += f"<strong>{key}:</strong> {value}<br>"
    return formatted_info


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
