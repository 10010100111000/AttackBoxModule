from flask import Flask, abort, make_response, render_template, request, send_file
from itsdangerous import BadSignature, URLSafeSerializer
import os
import random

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
    return render_template("support.html")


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
