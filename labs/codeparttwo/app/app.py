from flask import Flask, render_template, request, redirect, url_for, session, jsonify, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.exc import IntegrityError
from pathlib import Path
import hashlib
import js2py

# This is intentionally the original vulnerable execution path.
# CVE-2024-28397 affects js2py <= 0.74; disabling pyimport does not create
# a safe JavaScript sandbox.
js2py.disable_pyimport()

APP_DIR = Path(__file__).resolve().parent
app = Flask(__name__)
app.secret_key = "S3cr3tK3yC0d3PartTw0"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///users.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)


class CodeSnippet(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    code = db.Column(db.Text, nullable=False)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect(url_for("login"))
    user_codes = (
        CodeSnippet.query.filter_by(user_id=session["user_id"])
        .order_by(CodeSnippet.id.desc())
        .all()
    )
    return render_template("dashboard.html", codes=user_codes)


@app.route("/register", methods=["GET", "POST"])
def register():
    error = None
    if request.method == "POST":
        username = (request.form.get("username") or "").strip()
        password = request.form.get("password") or ""
        if not username or not password:
            error = "Username and password are required."
        else:
            password_hash = hashlib.md5(password.encode()).hexdigest()
            new_user = User(username=username, password_hash=password_hash)
            db.session.add(new_user)
            try:
                db.session.commit()
            except IntegrityError:
                db.session.rollback()
                error = "That username is already registered."
            else:
                return redirect(url_for("login"))
    return render_template("register.html", error=error)


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        username = (request.form.get("username") or "").strip()
        password = request.form.get("password") or ""
        password_hash = hashlib.md5(password.encode()).hexdigest()
        user = User.query.filter_by(
            username=username, password_hash=password_hash
        ).first()
        if user:
            session.clear()
            session["user_id"] = user.id
            session["username"] = username
            return redirect(url_for("dashboard"))
        error = "Invalid credentials"
    return render_template("login.html", error=error)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))


@app.route("/save_code", methods=["POST"])
def save_code():
    if "user_id" not in session:
        return jsonify({"error": "User not logged in"}), 401
    payload = request.get_json(silent=True) or {}
    code = payload.get("code")
    if not isinstance(code, str) or not code.strip():
        return jsonify({"error": "Code cannot be empty"}), 400
    new_code = CodeSnippet(user_id=session["user_id"], code=code)
    db.session.add(new_code)
    db.session.commit()
    return jsonify({"message": "Code saved successfully"})


@app.route("/download")
def download():
    return send_from_directory(
        directory=str(APP_DIR / "static"),
        path="app.zip",
        as_attachment=True,
        download_name="app.zip",
    )


@app.route("/delete_code/<int:code_id>", methods=["POST"])
def delete_code(code_id):
    if "user_id" not in session:
        return jsonify({"error": "User not logged in"}), 401
    code = db.session.get(CodeSnippet, code_id)
    if code is None or code.user_id != session["user_id"]:
        return jsonify({"error": "Code not found"}), 404
    db.session.delete(code)
    db.session.commit()
    return jsonify({"message": "Code deleted successfully"})


@app.route("/run_code", methods=["POST"])
def run_code():
    # Intentionally no session check: the target application exposes this API
    # without authentication, matching the original attack surface.
    try:
        payload = request.get_json(silent=True) or {}
        code = payload.get("code")
        if not isinstance(code, str):
            return jsonify({"error": "Code must be a string"}), 400
        result = js2py.eval_js(code)
        return jsonify({"result": result})
    except Exception as exc:
        return jsonify({"error": str(exc)}), 400


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(host="0.0.0.0", port=8000, debug=False)
