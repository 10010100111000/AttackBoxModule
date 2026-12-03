from __future__ import annotations

import hashlib
import os
import uuid
from pathlib import Path

from flask import Flask, flash, redirect, render_template, request, send_from_directory, url_for
from flask_login import (
    LoginManager,
    UserMixin,
    current_user,
    login_required,
    login_user,
    logout_user,
)
from flask_sqlalchemy import SQLAlchemy
from pymatgen.io.cif import CifParser
from werkzeug.utils import secure_filename

BASE = Path(__file__).resolve().parent
UPLOAD_DIR = BASE / "uploads"
INSTANCE_DIR = BASE / "instance"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
INSTANCE_DIR.mkdir(parents=True, exist_ok=True)

app = Flask(__name__)
app.config["SECRET_KEY"] = "MyS3cretCh3mistry4PP"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///database.db"
app.config["UPLOAD_FOLDER"] = "uploads/"
app.config["ALLOWED_EXTENSIONS"] = {"cif"}

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = "login"


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), nullable=False, unique=True)
    password = db.Column(db.String(150), nullable=False)


class Structure(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    filename = db.Column(db.String(150), nullable=False)
    identifier = db.Column(db.String(100), nullable=False, unique=True)


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in app.config["ALLOWED_EXTENSIONS"]


def calculate_density(structure):
    # Preserve the original application's displayed density calculation.
    atomic_mass_si = 28.0855
    num_atoms = 2
    mass_unit_cell = num_atoms * atomic_mass_si
    mass_in_grams = mass_unit_cell * 1.66053906660e-24
    volume_in_cm3 = structure.lattice.volume * 1e-24
    return mass_in_grams / volume_in_cm3


def initialize_database():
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


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        if User.query.filter_by(username=username).first():
            flash("Username already exists.")
            return redirect(url_for("register"))
        if not username or not password:
            flash("Please provide a username and password.")
            return redirect(url_for("register"))
        hashed_password = hashlib.md5(password.encode()).hexdigest()
        new_user = User(username=username, password=hashed_password)
        db.session.add(new_user)
        db.session.commit()
        login_user(new_user)
        return redirect(url_for("dashboard"))
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        user = User.query.filter_by(username=username).first()
        if user and user.password == hashlib.md5(password.encode()).hexdigest():
            login_user(user)
            return redirect(url_for("dashboard"))
        flash("Invalid credentials")
    return render_template("login.html")


@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("index"))


@app.route("/example.cif")
def example_cif():
    return send_from_directory(BASE / "static", "example.cif", as_attachment=True)


@app.route("/dashboard")
@login_required
def dashboard():
    structures = Structure.query.filter_by(user_id=current_user.id).order_by(Structure.id.desc()).all()
    return render_template("dashboard.html", structures=structures)


@app.route("/upload", methods=["POST"])
@login_required
def upload_file():
    if "file" not in request.files:
        return redirect(request.url)
    uploaded = request.files["file"]
    if uploaded.filename == "":
        return redirect(request.url)
    if uploaded and allowed_file(uploaded.filename):
        filename = secure_filename(uploaded.filename)
        identifier = str(uuid.uuid4())
        filepath = os.path.join(app.config["UPLOAD_FOLDER"], identifier + "_" + filename)
        uploaded.save(filepath)
        new_structure = Structure(user_id=current_user.id, filename=filename, identifier=identifier)
        db.session.add(new_structure)
        db.session.commit()
        return redirect(url_for("dashboard"))
    flash("Only CIF files are accepted.")
    return redirect(url_for("dashboard"))


@app.route("/structure/<identifier>")
@login_required
def show_structure(identifier):
    structure_entry = Structure.query.filter_by(
        identifier=identifier, user_id=current_user.id
    ).first_or_404()
    filepath = os.path.join(
        app.config["UPLOAD_FOLDER"],
        structure_entry.identifier + "_" + structure_entry.filename,
    )
    database_path = INSTANCE_DIR / "database.db"
    app.logger.warning(
        "CHEMISTRY_DEBUG_DB_PATH=%s exists=%s size=%s",
        database_path,
        database_path.exists(),
        database_path.stat().st_size if database_path.exists() else -1,
    )
    parser = CifParser(filepath)
    for cif_block in parser._cif.data.values():
        transform = cif_block.data.get("_space_group_magn.transform_BNS_Pp_abc")
        if transform:
            app.logger.warning("CHEMISTRY_DEBUG_TRANSFORM=%r", transform)
    import builtins
    original_eval = builtins.eval

    def diagnostic_eval(expression, globals=None, locals=None):
        try:
            result = original_eval(expression, globals, locals)
            app.logger.warning("CHEMISTRY_DEBUG_EVAL_OK type=%s result=%r", type(result).__name__, result)
            return result
        except Exception:
            app.logger.exception("CHEMISTRY_DEBUG_EVAL_ERROR expression=%r", expression)
            raise

    builtins.eval = diagnostic_eval
    try:
        parsed_structures = parser.parse_structures()
    finally:
        builtins.eval = original_eval

    structure_data = []
    for structure in parsed_structures:
        sites = [
            {
                "label": site.species_string,
                "x": float(site.frac_coords[0]),
                "y": float(site.frac_coords[1]),
                "z": float(site.frac_coords[2]),
            }
            for site in structure.sites
        ]
        lattice = structure.lattice
        lattice_data = {
            "a": float(lattice.a),
            "b": float(lattice.b),
            "c": float(lattice.c),
            "alpha": float(lattice.alpha),
            "beta": float(lattice.beta),
            "gamma": float(lattice.gamma),
            "volume": float(lattice.volume),
        }
        structure_data.append(
            {
                "formula": structure.formula,
                "lattice": lattice_data,
                "density": calculate_density(structure),
                "sites": sites,
            }
        )

    return render_template("structure.html", structures=structure_data)


@app.route("/delete_structure/<identifier>", methods=["POST"])
@login_required
def delete_structure(identifier):
    structure = Structure.query.filter_by(
        identifier=identifier, user_id=current_user.id
    ).first_or_404()
    filepath = os.path.join(
        app.config["UPLOAD_FOLDER"],
        structure.identifier + "_" + structure.filename,
    )
    if os.path.exists(filepath):
        os.remove(filepath)
    db.session.delete(structure)
    db.session.commit()
    return redirect(url_for("dashboard"))



if __name__ == "__main__":
    initialize_database()
    app.run(host="0.0.0.0", port=5000)
