"""A genuine Flask/SQLite Python editor rebuilt from observed HTB Code features.

Intentionally ineffective substring restrictions preserve the original training
mechanism; this application must only run on an isolated lab network.
"""
import contextlib
import hashlib
import io
import os
import signal
import traceback

from flask import Flask, abort, flash, jsonify, redirect, render_template, request, session, url_for
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("CODE_SESSION_SECRET", "code-lab-session-2026")
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///database.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["MAX_CONTENT_LENGTH"] = 128 * 1024
db = SQLAlchemy(app)


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), nullable=False, unique=True)
    password = db.Column(db.String(32), nullable=False)


class Code(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    code = db.Column(db.Text, nullable=False)
    name = db.Column(db.String(120), nullable=False)


def md5(value):
    return hashlib.md5(value.encode("utf-8")).hexdigest()


def current_user():
    uid = session.get("user_id")
    return db.session.get(User, uid) if isinstance(uid, int) else None


@app.context_processor
def navigation():
    return {"member": current_user()}


@app.get("/")
def index():
    source = 'print("Hello, world!")'
    selected = request.args.get("code_id", type=int)
    if selected and current_user():
        row = Code.query.filter_by(id=selected, user_id=session["user_id"]).first()
        if row:
            source = row.code
    return render_template("index.html", code=source)


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        if not 3 <= len(username) <= 80 or not 6 <= len(password) <= 128:
            flash("Username must have 3–80 characters and password at least six.")
        elif User.query.filter_by(username=username).first():
            flash("Username is already in use.")
        else:
            db.session.add(User(username=username, password=md5(password)))
            db.session.commit()
            flash("Registration successful! You can now log in.")
            return redirect(url_for("login"))
    return render_template("auth.html", heading="Create an account", action="register")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = User.query.filter_by(username=request.form.get("username", "")).first()
        password = request.form.get("password", "")
        if user and user.password == md5(password):
            session.clear()
            session["user_id"] = user.id
            flash("Login successful!")
            return redirect(url_for("index"))
        flash("Invalid credentials. Please try again.")
    return render_template("auth.html", heading="Sign in", action="login")


@app.get("/logout")
def logout():
    session.clear()
    flash("You have signed out.")
    return redirect(url_for("index"))


@app.get("/about")
def about():
    return render_template("about.html")


@app.get("/codes")
def codes():
    user = current_user()
    if not user:
        return redirect(url_for("login"))
    mine = Code.query.filter_by(user_id=user.id).order_by(Code.id.desc()).all()
    return render_template("codes.html", codes=mine)


@app.post("/save_code")
def save_code():
    user = current_user()
    if not user:
        return jsonify(error="Please sign in before saving code."), 401
    name = request.form.get("name", "").strip()
    source = request.form.get("code", "")
    if not 1 <= len(name) <= 120 or not 1 <= len(source) <= 12000:
        return jsonify(error="Provide a name and a code snippet (max 12,000 characters)."), 400
    existing = request.form.get("code_id", type=int)
    item = Code.query.filter_by(id=existing, user_id=user.id).first() if existing else None
    if item:
        item.name, item.code = name, source
    else:
        item = Code(name=name, code=source, user_id=user.id)
        db.session.add(item)
    db.session.commit()
    return jsonify(success=True, code_id=item.id, name=item.name)


@app.post("/delete_code/<int:code_id>")
def delete_code(code_id):
    user = current_user()
    if not user:
        return redirect(url_for("login"))
    item = Code.query.filter_by(id=code_id, user_id=user.id).first()
    if not item:
        abort(404)
    db.session.delete(item)
    db.session.commit()
    flash("Code deleted.")
    return redirect(url_for("codes"))


@app.post("/run_code")
def run_code():
    source = request.form.get("code", "")
    if request.is_json:
        source = (request.get_json(silent=True) or {}).get("code", "")
    if not isinstance(source, str) or len(source) > 12000:
        return jsonify(error="Code must be text shorter than 12,000 characters."), 400
    blocked = ("import", "open", "os", "subprocess", "system", "eval", "exec", "__builtins__")
    if any(word in source.lower() for word in blocked):
        return jsonify(error="Use of restricted keywords is not allowed.",
                       output="Use of restricted keywords is not allowed.")
    output = io.StringIO()
    previous = signal.getsignal(signal.SIGALRM)

    def timeout(*_args):
        raise TimeoutError("Execution timed out.")

    try:
        signal.signal(signal.SIGALRM, timeout)
        signal.alarm(3)
        # This real Python namespace exposes imported application modules.
        # It is deliberately not a secure sandbox.
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
            exec(compile(source, "<editor>", "exec"), globals(), {})
    except Exception:
        output.write(traceback.format_exc(limit=3))
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, previous)
    return jsonify(output=output.getvalue(), result=output.getvalue())


with app.app_context():
    db.create_all()
    # Original-style pre-existing users are stored as MD5 verifiers.
    accounts = {
        "development": "759b74ce43947f5f4c91aeddc3e5bad3",
        "martin": "3de6f30c4a09c27fc71932bfc68474be",
    }
    for username, verifier in accounts.items():
        if not User.query.filter_by(username=username).first():
            db.session.add(User(username=username, password=verifier))
    db.session.commit()

    # A mundane saved snippet is present in the original Code editor data.
    sample_user = User.query.filter_by(username="development").first()
    if sample_user and not Code.query.filter_by(user_id=sample_user.id, name="Test").first():
        db.session.add(Code(user_id=sample_user.id, name="Test",
                            code='print("Functionality test")'))
        db.session.commit()
