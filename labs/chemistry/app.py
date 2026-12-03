from __future__ import annotations

import hashlib
import os
import uuid
from pathlib import Path

from flask import Flask, abort, flash, redirect, render_template, request, send_from_directory, url_for
from flask_login import LoginManager, UserMixin, current_user, login_required, login_user, logout_user
from flask_sqlalchemy import SQLAlchemy
from pymatgen.io.cif import CifParser
from werkzeug.utils import secure_filename

BASE = Path(__file__).resolve().parent
UPLOAD_DIR = BASE / "uploads"
INSTANCE_DIR = BASE / "instance"
INSTANCE_DIR.mkdir(parents=True, exist_ok=True)
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

app = Flask(__name__)
app.config.update(
    SECRET_KEY="MyS3cretCh3mistry4PP",
    SQLALCHEMY_DATABASE_URI=f"sqlite:///{INSTANCE_DIR / 'database.db'}",
    SQLALCHEMY_TRACK_MODIFICATIONS=False,
    UPLOAD_FOLDER=str(UPLOAD_DIR),
    MAX_CONTENT_LENGTH=8 * 1024 * 1024,
)
db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = "login"


class User(UserMixin, db.Model):
    __tablename__ = "user"
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(32), nullable=False)


class Structure(db.Model):
    __tablename__ = "structure"
    id = db.Column(db.String(36), primary_key=True)
    filename = db.Column(db.String(255), nullable=False)
    original_name = db.Column(db.String(255), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    created_at = db.Column(db.DateTime, server_default=db.func.current_timestamp())


@login_manager.user_loader
def load_user(user_id: str):
    return db.session.get(User, int(user_id))


def md5_password(value: str) -> str:
    return hashlib.md5(value.encode("utf-8")).hexdigest()


def initialize_database() -> None:
    with app.app_context():
        db.create_all()
        seed_users = {
            "admin": "2861debaf8d99436a10ed6f75a252abf",
            "app": "197865e46b878d9e74a0346b6d59886a",
            "rosa": "63ed86ee9f624c7b14f1d4f43dc251a5",
            "robert": "02fcf7cfc10adc37959fb21f06c6b467",
            "jobert": "3dec299e06f7ed187bac06bd3b670ab2",
            "carlos": "9ad48828b0955513f7cf0f7f6510c8f8",
            "peter": "6845c17d298d95aa942127bdad2ceb9b",
            "victoria": "c3601ad2286a4293868ec2a4bc606ba3",
            "tania": "a4aa55e816205dc0389591c9f82f43bb",
            "eusebio": "6cad48078d0241cca9a7b322ecd073b3",
            "gelacia": "4af70c80b68267012ecdac9a7e916d18",
            "fabian": "4e5d71f53fdd2eabdbabb233113b5dc0",
            "axel": "9347f9724ca083b17e39555c36fd9007",
            "kristel": "6896ba7b11a62cacffbdaded457c6d92",
            "0xdf": "465e929fc1e0853025faad58fc8cb47d",
        }
        for username, password_hash in seed_users.items():
            if not User.query.filter_by(username=username).first():
                db.session.add(User(username=username, password=password_hash))
        db.session.commit()


@app.get("/")
def index():
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        if not username or not password or len(username) > 80:
            flash("Please provide a username and password.")
        elif User.query.filter_by(username=username).first():
            flash("Username already exists.")
        else:
            db.session.add(User(username=username, password=md5_password(password)))
            db.session.commit()
            flash("Account created. Please log in.")
            return redirect(url_for("login"))
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = User.query.filter_by(username=username).first()
        if user and user.password == md5_password(password):
            login_user(user)
            return redirect(url_for("dashboard"))
        flash("Invalid credentials.")
    return render_template("login.html")


@app.get("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("index"))


@app.get("/example.cif")
def example_cif():
    return send_from_directory("/opt/chemistry-samples", "example.cif", as_attachment=True)


@app.get("/dashboard")
@login_required
def dashboard():
    structures = Structure.query.filter_by(user_id=current_user.id).order_by(Structure.created_at.desc()).all()
    return render_template("dashboard.html", structures=structures)


@app.post("/upload")
@login_required
def upload():
    uploaded = request.files.get("file")
    if not uploaded or not uploaded.filename:
        flash("Choose a CIF file.")
        return redirect(url_for("dashboard"))
    original = secure_filename(uploaded.filename)
    if not original.lower().endswith(".cif"):
        flash("Only CIF files are accepted.")
        return redirect(url_for("dashboard"))
    identifier = str(uuid.uuid4())
    stored_name = f"{identifier}.cif"
    uploaded.save(UPLOAD_DIR / stored_name)
    db.session.add(Structure(id=identifier, filename=stored_name, original_name=original, user_id=current_user.id))
    db.session.commit()
    flash("Structure uploaded. Open it to analyze the crystallographic data.")
    return redirect(url_for("dashboard"))


@app.get("/structure/<identifier>")
@login_required
def view_structure(identifier: str):
    structure = Structure.query.filter_by(id=identifier, user_id=current_user.id).first_or_404()
    path = UPLOAD_DIR / structure.filename
    # The uploaded CIF is parsed by the real vulnerable pymatgen implementation.
    parser = CifParser(str(path))
    parsed = parser.parse_structures(primitive=False)
    if not parsed:
        abort(422, "No crystallographic structure could be parsed.")
    crystal = parsed[0]
    summary = {
        "formula": crystal.composition.reduced_formula,
        "sites": len(crystal),
        "lattice": " x ".join(f"{length:.3f}" for length in crystal.lattice.abc),
        "space_group": str(crystal.get_space_group_info()[0]),
    }
    return render_template("structure.html", structure=structure, summary=summary)


@app.post("/delete_structure/<identifier>")
@login_required
def delete_structure(identifier: str):
    structure = Structure.query.filter_by(id=identifier, user_id=current_user.id).first_or_404()
    (UPLOAD_DIR / structure.filename).unlink(missing_ok=True)
    db.session.delete(structure)
    db.session.commit()
    flash("Structure deleted.")
    return redirect(url_for("dashboard"))


@app.get("/healthz")
def healthz():
    return {"status": "ok"}


if __name__ == "__main__":
    initialize_database()
    app.run(host="0.0.0.0", port=5000)
