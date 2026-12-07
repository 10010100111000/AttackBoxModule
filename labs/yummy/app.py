import hashlib
import os
import secrets
import shutil
import tempfile
from datetime import datetime, timedelta, timezone
from urllib.parse import quote

import jwt
import pymysql.cursors
from flask import (
    Flask,
    flash,
    jsonify,
    make_response,
    redirect,
    render_template,
    request,
    send_file,
    url_for,
)
from ics import Calendar, Event
from pymysql.constants import CLIENT

from config import signature
from middleware.verification import verify_token


app = Flask(__name__, static_url_path="/static")
app.secret_key = os.environ.get("FLASK_SESSION_KEY") or secrets.token_hex(32)

# The single-process Gunicorn configuration is intentional: the original app
# used one process-global temp_dir between /reminder and /export requests.
temp_dir = ""

db_config = {
    "host": "127.0.0.1",
    "port": 3306,
    "user": "chef",
    "password": "3wDo7gSRZIwIHRxZ!",
    "database": "yummy_db",
    "cursorclass": pymysql.cursors.DictCursor,
    "client_flag": CLIENT.MULTI_STATEMENTS,
}


def db_connect():
    return pymysql.connect(**db_config)


def request_data():
    return request.get_json(silent=True) or request.form


def validate_login():
    try:
        (email, current_role), status_code = verify_token()
        if email and status_code == 200 and current_role == "administrator":
            return current_role
        if email and status_code == 200:
            return email
    except Exception:
        return None
    return None


@app.context_processor
def inject_navigation_state():
    identity = validate_login()
    return {
        "current_user": identity if identity and identity != "administrator" else None,
        "is_admin": identity == "administrator",
    }


@app.route("/healthz")
def healthz():
    return jsonify(status="ok")


@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/menu")
def menu():
    return render_template("menu-classic.html")


@app.route("/reservation")
def reservation():
    return render_template("reservation.html")


@app.route("/blog")
def blog():
    return render_template("blog.html")


@app.route("/blog/story")
def blog_story():
    connection = db_connect()
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT name, comment, created_at FROM blog_comments "
                "ORDER BY comment_id DESC LIMIT 20"
            )
            comments = cursor.fetchall()
    finally:
        connection.close()
    return render_template("blog-details.html", comments=comments)


@app.route("/blog/comment", methods=["POST"])
def blog_comment():
    data = request_data()
    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    message = (data.get("message") or "").strip()
    if not name or not email or not message:
        flash("Please provide your name, email and comment.", "error")
        return redirect(url_for("blog_story"))

    connection = db_connect()
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "INSERT INTO blog_comments (name, email, comment) VALUES (%s, %s, %s)",
                (name, email, message),
            )
            connection.commit()
    finally:
        connection.close()

    flash("Your comment has been submitted.", "success")
    return redirect(url_for("blog_story"))


@app.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "GET":
        return render_template("contact.html")

    data = request_data()
    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    phone = (data.get("phone") or "").strip()
    message = (data.get("message") or "").strip()
    if not name or not email or not message:
        flash("Please provide your name, email and message.", "error")
        return redirect(url_for("contact"))

    connection = db_connect()
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "INSERT INTO contact_messages (name, email, phone, message) VALUES (%s, %s, %s, %s)",
                (name, email, phone, message),
            )
            connection.commit()
    finally:
        connection.close()

    flash("Thank you. Your message has been recorded.", "success")
    return redirect(url_for("contact"))


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "GET":
        return render_template("register.html")

    data = request_data()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    if not email or not password:
        return jsonify(error="email or password is missing"), 400
    if len(password) < 8:
        return jsonify(error="password must contain at least 8 characters"), 400

    password_hash = hashlib.sha256(password.encode()).hexdigest()
    role_id = "customer_" + secrets.token_hex(4)
    connection = db_connect()
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT user_id FROM users WHERE email=%s", (email,))
            if cursor.fetchone():
                return jsonify(error="Email already exists"), 400
            cursor.execute(
                "INSERT INTO users (email, password, role_id) VALUES (%s, %s, %s)",
                (email, password_hash, role_id),
            )
            connection.commit()
    finally:
        connection.close()
    return jsonify(message="User registered successfully"), 201


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("login.html")

    data = request_data()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    if not email or not password:
        return jsonify(message="email or password is missing"), 400

    password_hash = hashlib.sha256(password.encode()).hexdigest()
    connection = db_connect()
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT * FROM users WHERE email=%s AND password=%s",
                (email, password_hash),
            )
            user = cursor.fetchone()
            if not user:
                return jsonify(message="Invalid email or password"), 401

            payload = {
                "email": email,
                "role": user["role_id"],
                "iat": datetime.now(timezone.utc),
                "exp": datetime.now(timezone.utc) + timedelta(seconds=3600),
                "jwk": {"kty": "RSA", "n": str(signature.n), "e": signature.e},
            }
            access_token = jwt.encode(
                payload,
                signature.key.export_key(),
                algorithm="RS256",
            )
            response = make_response(jsonify(access_token=access_token), 200)
            response.set_cookie(
                "X-AUTH-Token",
                access_token,
                httponly=False,
                samesite="Lax",
                path="/",
            )
            return response
    finally:
        connection.close()


@app.route("/logout")
def logout():
    response = make_response(redirect(url_for("login")))
    response.set_cookie("X-AUTH-Token", "", expires=0, path="/")
    return response


@app.route("/book", methods=["GET", "POST"])
def book():
    if request.method == "GET":
        return redirect(url_for("index") + "#book-a-table")

    data = request_data()
    try:
        name = (data.get("name") or "").strip()
        date = (data.get("date") or "").strip()
        time = (data.get("time") or "").strip()
        email = (data.get("email") or "").strip().lower()
        phone = (data.get("phone") or "").strip()
        people = int(data.get("people") or 0)
        message = (data.get("message") or "").strip()

        if not all((name, date, time, email)) or people < 1 or people > 20:
            raise ValueError("invalid reservation details")
        datetime.strptime(date, "%Y-%m-%d")

        connection = db_connect()
        try:
            with connection.cursor() as cursor:
                sql = (
                    "INSERT INTO appointments "
                    "(appointment_name, appointment_email, appointment_phone, "
                    "appointment_date, appointment_time, appointment_people, "
                    "appointment_message, role_id) "
                    "VALUES (%s, %s, %s, %s, %s, %s, %s, %s)"
                )
                cursor.execute(
                    sql,
                    (name, email, phone, date, time, people, message, "customer"),
                )
                connection.commit()
        finally:
            connection.close()

        flash(
            "Your booking request was sent. You can manage your appointment from your account.",
            "success",
        )
    except (ValueError, TypeError):
        flash("Error processing your request. Please check the reservation details.", "error")
    except Exception:
        app.logger.exception("Reservation submission failed")
        flash("We could not save your reservation. Please try again.", "error")

    return redirect(url_for("index") + "#book-a-table")


def generate_ics_file(name, date, time, email, num_people, message):
    global temp_dir
    temp_dir = tempfile.mkdtemp()
    current_date_time = datetime.now()
    formatted_date_time = current_date_time.strftime("%Y%m%d_%H%M%S")

    calendar = Calendar()
    event = Event()
    event.name = name
    event.begin = datetime.strptime(str(date), "%Y-%m-%d")
    event.description = (
        f"Email: {email}\nNumber of People: {num_people}\nMessage: {message}"
    )
    calendar.events.add(event)

    filename = quote("Yummy_reservation_" + formatted_date_time + ".ics")
    temp_file_path = os.path.join(temp_dir, filename)
    with open(temp_file_path, "w", encoding="utf-8") as handle:
        handle.write(calendar.serialize())
    return os.path.basename(temp_file_path)


@app.route("/dashboard", methods=["GET"])
def dashboard():
    identity = validate_login()
    if identity is None:
        return redirect(url_for("login"))
    if identity == "administrator":
        return redirect(url_for("admindashboard"))

    connection = db_connect()
    try:
        with connection.cursor() as cursor:
            sql = (
                "SELECT appointment_id, appointment_name, appointment_email, "
                "appointment_date, appointment_time, appointment_people, "
                "appointment_message FROM appointments WHERE appointment_email=%s"
            )
            cursor.execute(sql, (identity,))
            appointments = cursor.fetchall()
    finally:
        connection.close()

    appointments_sorted = sorted(
        appointments,
        key=lambda row: row["appointment_id"],
    )
    return render_template("dashboard.html", appointments=appointments_sorted)


@app.route("/delete/<appointID>")
def delete_appointment(appointID):
    identity = validate_login()
    if identity is None:
        return redirect(url_for("login"))

    connection = db_connect()
    try:
        with connection.cursor() as cursor:
            if identity == "administrator":
                cursor.execute(
                    "DELETE FROM appointments WHERE appointment_id=%s",
                    (appointID,),
                )
            else:
                cursor.execute(
                    "DELETE FROM appointments WHERE appointment_id=%s AND appointment_email=%s",
                    (appointID, identity),
                )
            connection.commit()
    finally:
        connection.close()

    flash("Reservation deleted successfully.", "success")
    return redirect(
        url_for("admindashboard")
        if identity == "administrator"
        else url_for("dashboard")
    )


@app.route("/reminder/<appointID>")
def reminder_file(appointID):
    identity = validate_login()
    if identity is None or identity == "administrator":
        return redirect(url_for("login"))

    connection = db_connect()
    try:
        with connection.cursor() as cursor:
            sql = (
                "SELECT appointment_id, appointment_name, appointment_email, "
                "appointment_date, appointment_time, appointment_people, "
                "appointment_message FROM appointments "
                "WHERE appointment_email=%s AND appointment_id=%s"
            )
            result = cursor.execute(sql, (identity, appointID))
            if result:
                appointment = cursor.fetchone()
            else:
                appointment = None
    finally:
        connection.close()

    if not appointment:
        flash("The reservation could not be found.", "error")
        return redirect(url_for("dashboard"))

    filename = generate_ics_file(
        appointment["appointment_name"],
        appointment["appointment_date"],
        appointment["appointment_time"],
        appointment["appointment_email"],
        appointment["appointment_people"],
        appointment["appointment_message"],
    )
    flash("Reservation downloaded successfully.", "success")
    return redirect(url_for("export_file", filename=filename))


@app.route("/export/<path:filename>")
def export_file(filename):
    validation = validate_login()
    if validation is None:
        return redirect(url_for("login"))

    filepath = os.path.join(temp_dir, filename)
    if os.path.exists(filepath):
        content = send_file(filepath, as_attachment=True)
        shutil.rmtree(temp_dir)
        return content

    shutil.rmtree(temp_dir)
    return "File not found", 404


@app.route("/admindashboard", methods=["GET"])
def admindashboard():
    validation = validate_login()
    if validation != "administrator":
        return redirect(url_for("login"))

    connection = db_connect()
    appointments = []
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT * FROM appointments")
            cursor.fetchall()

            search_query = request.args.get("s", "")
            order_query = request.args.get("o", "")
            sql = (
                "SELECT * FROM appointments "
                "WHERE appointment_email LIKE %s "
                "ORDER BY appointment_date " + order_query
            )
            cursor.execute(sql, ("%" + search_query + "%",))
            appointments = cursor.fetchall()
    except Exception:
        app.logger.exception("Administrator reservation query failed")
        flash("The reservation list could not be loaded.", "error")
    finally:
        connection.close()

    return render_template(
        "admin.html",
        appointments=appointments,
        search_query=request.args.get("s", ""),
        order_query=request.args.get("o", ""),
    )


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=3000, threaded=True)
