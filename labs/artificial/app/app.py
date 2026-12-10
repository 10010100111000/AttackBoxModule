#!/usr/bin/env python3
import hashlib
import os
import uuid

import numpy as np
import tensorflow as tf
from flask import Flask, abort, flash, redirect, render_template, request, send_file, session, url_for
from flask_sqlalchemy import SQLAlchemy
from werkzeug.utils import secure_filename

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(BASE_DIR, "models")
os.makedirs(MODEL_DIR, exist_ok=True)

app = Flask(__name__)
# The real Flask session-signing key is supplied to the Gunicorn worker through
# Supervisor. It is deliberately readable by the app identity, not by gael.
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "Sup3rS3cr3tKey4rtIfici4L")
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(BASE_DIR, "instance", "users.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["UPLOAD_FOLDER"] = MODEL_DIR
app.config["MAX_CONTENT_LENGTH"] = 24 * 1024 * 1024

db = SQLAlchemy(app)


class User(db.Model):
    __tablename__ = "user"
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(160), unique=True, nullable=False)
    password = db.Column(db.String(64), nullable=False)


class Model(db.Model):
    __tablename__ = "model"
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(255), nullable=False)
    path = db.Column(db.String(512), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)


def current_user():
    if "user_id" not in session:
        return None
    return db.session.get(User, session["user_id"])


def login_required():
    user = current_user()
    if user is None:
        return redirect(url_for("login"))
    return user


@app.get("/health")
def health():
    return "ok", 200


@app.get("/")
def index():
    return render_template("index.html", user=current_user())


@app.get("/guide")
def guide():
    return render_template("guide.html", user=current_user())


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not username or not email or not password:
            flash("All fields are required.")
            return render_template("register.html")
        if User.query.filter((User.username == username) | (User.email == email)).first():
            flash("That account already exists.")
            return render_template("register.html")
        digest = hashlib.md5(password.encode("utf-8")).hexdigest()
        user = User(username=username, email=email, password=digest)
        db.session.add(user)
        db.session.commit()
        session["user_id"] = user.id
        return redirect(url_for("dashboard"))
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        digest = hashlib.md5(password.encode("utf-8")).hexdigest()
        user = User.query.filter_by(username=username, password=digest).first()
        if user is None:
            flash("Invalid username or password.")
            return render_template("login.html")
        session["user_id"] = user.id
        return redirect(url_for("dashboard"))
    return render_template("login.html")


@app.get("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))


@app.get("/requirements.txt")
def requirements():
    return "tensorflow-cpu==2.13.1\n", 200, {"Content-Type": "text/plain; charset=utf-8"}


@app.get("/Dockerfile")
def model_dockerfile():
    return send_file(os.path.join(BASE_DIR, "public", "Dockerfile"), mimetype="text/plain")


@app.get("/dashboard")
def dashboard():
    user = login_required()
    if not isinstance(user, User):
        return user
    models = Model.query.filter_by(user_id=user.id).order_by(Model.id.desc()).all()
    return render_template("dashboard.html", user=user, models=models)


@app.post("/upload")
def upload():
    user = login_required()
    if not isinstance(user, User):
        return user
    uploaded = request.files.get("model")
    if uploaded is None or not uploaded.filename:
        abort(400, "A model file is required")
    original = secure_filename(uploaded.filename)
    if not original.lower().endswith(".h5"):
        abort(400, "Only HDF5 .h5 models are supported")
    stored = uuid.uuid4().hex + "_" + original
    path = os.path.join(app.config["UPLOAD_FOLDER"], stored)
    uploaded.save(path)
    record = Model(filename=original, path=path, user_id=user.id)
    db.session.add(record)
    db.session.commit()
    return redirect(url_for("dashboard"))


@app.get("/predict/<int:model_id>")
def predict(model_id):
    user = login_required()
    if not isinstance(user, User):
        return user
    record = Model.query.filter_by(id=model_id, user_id=user.id).first_or_404()
    # The original application loads user-supplied legacy HDF5 models and evaluates
    # their Lambda layer. TensorFlow CPU 2.13.1 is intentionally retained here.
    try:
        model = tf.keras.models.load_model(record.path, compile=False)
        prediction = model.predict(np.zeros((1, 64), dtype=np.float32), verbose=0)
    except (OSError, ValueError, tf.errors.OpError):
        return render_template(
            "predictions.html", user=user, filename=record.filename,
            result="This model cannot be evaluated. Check that it is a complete HDF5 Keras model accepting 64 input features.",
        ), 422
    return render_template("predictions.html", user=user, filename=record.filename, result=str(prediction.tolist()))


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(host="127.0.0.1", port=5000)
