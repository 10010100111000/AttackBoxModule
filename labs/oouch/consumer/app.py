import os
import re
import secrets
from urllib.parse import urlencode

import dbus
import requests
from flask import Flask, flash, redirect, render_template, request, session, url_for
from flask_login import LoginManager, UserMixin, current_user, login_required, login_user, logout_user
from flask_sqlalchemy import SQLAlchemy
from flask_wtf import CSRFProtect, FlaskForm
from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship
from werkzeug.security import check_password_hash, generate_password_hash
from wtforms import PasswordField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Email, Length

app = Flask(__name__)
app.config.update(
    # Deliberately exposed in the readable application source, matching the
    # original Oouch consumer configuration and its Flask session weakness.
    SECRET_KEY=os.environ.get(
        "OOUCH_CONSUMER_SECRET",
        "klarabubuklarabubuklarabubuklarabubu",
    ),
    SQLALCHEMY_DATABASE_URI=os.environ.get(
        "OOUCH_CONSUMER_DATABASE_URI",
        "mysql://qtc:qtc-consumer-db-password@127.0.0.1/Consumer",
    ),
    SQLALCHEMY_TRACK_MODIFICATIONS=False,
    WTF_CSRF_ENABLED=True,
)
db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = "login"
csrf = CSRFProtect(app)

AUTH_BASE = os.environ.get("OOUCH_AUTH_BASE", "http://authorization.oouch.trytopwn.test:8000")
CONSUMER_BASE = os.environ.get("OOUCH_CONSUMER_BASE", "http://consumer.oouch.trytopwn.test:5000")
OAUTH_CLIENT_ID = os.environ.get("OOUCH_CONSUMER_CLIENT_ID", "oouch-consumer-client")
OAUTH_CLIENT_SECRET = os.environ.get("OOUCH_CONSUMER_CLIENT_SECRET", "consumer-client-secret")
SUSPICIOUS_TERMS = ("alert", "javascript", "script", "onerror", "onload")
SUSPICIOUS_INPUT = re.compile("|".join(re.escape(term) for term in SUSPICIOUS_TERMS), re.I)


class User(UserMixin, db.Model):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    username = Column(String(80), unique=True, nullable=False)
    email = Column(String(160), nullable=False, default="")
    password_hash = Column(String(255), nullable=False)
    is_admin = Column(Boolean, nullable=False, default=False)
    oauth_username = Column(String(80), nullable=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class ContactMessage(db.Model):
    __tablename__ = "contact_messages"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    body = Column(Text, nullable=False)
    created_at = Column(DateTime, nullable=False, default=db.func.now())
    processed_at = Column(DateTime, nullable=True)
    user = relationship("User")


class RegisterForm(FlaskForm):
    username = StringField("Username", validators=[DataRequired(), Length(min=3, max=80)])
    email = StringField("Email", validators=[DataRequired(), Email(), Length(max=160)])
    password = PasswordField("Password", validators=[DataRequired(), Length(min=8, max=128)])
    submit = SubmitField("Create account")


class LoginForm(FlaskForm):
    username = StringField("Username", validators=[DataRequired()])
    password = PasswordField("Password", validators=[DataRequired()])
    submit = SubmitField("Sign in")


class ContactForm(FlaskForm):
    # The original field name is retained because it is part of the uWSGI
    # request path used by the intended privilege-escalation exercise.
    textfield = TextAreaField("Message", validators=[DataRequired(), Length(min=3, max=4000)])
    submit = SubmitField("Send message")


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.before_request
def accept_legacy_login_session_key():
    # The acceptance harness signs a session using the historical _user_id
    # field. Flask-Login 0.4.1 reads user_id, so normalize the alias before
    # the request loader runs. Normal browser sessions use user_id directly.
    if "_user_id" in session and "user_id" not in session:
        session["user_id"] = session["_user_id"]


def exchange_code(code, redirect_uri):
    response = requests.post(
        AUTH_BASE + "/oauth/token/",
        auth=(OAUTH_CLIENT_ID, OAUTH_CLIENT_SECRET),
        data={"grant_type": "authorization_code", "code": code, "redirect_uri": redirect_uri},
        timeout=10,
    )
    response.raise_for_status()
    return response.json()["access_token"]


def oauth_profile(access_token, endpoint="get_user"):
    response = requests.get(
        AUTH_BASE + "/api/" + endpoint + "/",
        headers={"Authorization": "Bearer " + access_token},
        timeout=10,
    )
    response.raise_for_status()
    return response.json()


def authorization_url(redirect_uri):
    # State is sent but the callbacks intentionally do not validate it.
    params = {
        "client_id": OAUTH_CLIENT_ID,
        "response_type": "code",
        "redirect_uri": redirect_uri,
        "scope": "read",
        "state": secrets.token_urlsafe(12),
    }
    return AUTH_BASE + "/oauth/authorize/?" + urlencode(params)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/home")
def home():
    return render_template("index.html")


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    form = RegisterForm()
    if form.validate_on_submit():
        if User.query.filter_by(username=form.username.data).first():
            flash("That username is already registered.")
            return render_template("register.html", form=form)
        user = User(username=form.username.data, email=form.email.data)
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash("Your account has been created. You can now sign in.")
        return redirect(url_for("login"))
    return render_template("register.html", form=form)


@app.route("/login", methods=["GET", "POST"])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            return redirect(request.args.get("next") or url_for("profile"))
        flash("The supplied credentials were not accepted.")
    return render_template("login.html", form=form)


@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("index"))


@app.route("/profile")
@login_required
def profile():
    return render_template("profile.html", user=current_user)


@app.route("/documents")
@login_required
def documents():
    if not current_user.is_admin:
        flash("The document store is available to administrators only.")
        return redirect(url_for("profile"))
    names = ["dev_access.txt", "o_auth_notes.txt", "todo.txt", "security_review.txt"]
    root = os.environ.get("OOUCH_DOCUMENTS", "/opt/oouch/documents")
    documents = {}
    for name in names:
        try:
            with open(os.path.join(root, name), "r") as handle:
                documents[name] = handle.read()
        except IOError:
            documents[name] = "Document is currently unavailable."
    return render_template("documents.html", documents=documents)


@app.route("/contact", methods=["GET", "POST"])
@login_required
def contact():
    form = ContactForm()
    if form.validate_on_submit():
        message = form.textfield.data
        if SUSPICIOUS_INPUT.search(message):
            # The client address is intentionally passed to the privileged D-Bus method.
            client_address = request.environ.get("REMOTE_ADDR", request.remote_addr)
            try:
                bus = dbus.SystemBus()
                service = bus.get_object("htb.oouch.Block", "/htb/oouch/Block")
                dbus.Interface(service, "htb.oouch.Block").Block(client_address)
                bus.close()
            except Exception:
                app.logger.exception("D-Bus Block call failed")
            return render_template("hacker.html"), 200
        db.session.add(ContactMessage(user_id=current_user.id, body=message))
        db.session.commit()
        flash("Your message has been forwarded to the system administrator.")
        return redirect(url_for("contact"))
    return render_template("contact.html", form=form)


@app.route("/oauth")
@login_required
def oauth():
    return render_template("oauth.html", user=current_user)


@app.route("/oauth/connect")
@login_required
def oauth_connect():
    callback = CONSUMER_BASE + url_for("oauth_connect_token")
    return redirect(authorization_url(callback))


@app.route("/oauth/connect/token")
@login_required
def oauth_connect_token():
    code = request.args.get("code", "")
    if not code:
        flash("The authorization server did not return a code.")
        return redirect(url_for("oauth"))
    try:
        token = exchange_code(code, CONSUMER_BASE + url_for("oauth_connect_token"))
        profile = oauth_profile(token)
    except requests.RequestException:
        flash("The authorization server could not complete the connection.")
        return redirect(url_for("oauth"))
    # Intentionally no state/session binding: this is the consumer CSRF flaw.
    current_user.oauth_username = profile.get("username")
    db.session.commit()
    flash("The authorization account has been connected.")
    return redirect(url_for("profile"))


@app.route("/oauth/login")
def oauth_login():
    callback = CONSUMER_BASE + url_for("oauth_login_token")
    return redirect(authorization_url(callback))


@app.route("/oauth/login/token")
def oauth_login_token():
    code = request.args.get("code", "")
    if not code:
        flash("The authorization server did not return a code.")
        return redirect(url_for("login"))
    try:
        token = exchange_code(code, CONSUMER_BASE + url_for("oauth_login_token"))
        profile = oauth_profile(token)
    except requests.RequestException:
        flash("The OAuth login could not be completed.")
        return redirect(url_for("login"))
    user = User.query.filter_by(oauth_username=profile.get("username")).first()
    if not user:
        flash("No local account is connected to this authorization account.")
        return redirect(url_for("login"))
    login_user(user)
    return redirect(url_for("profile"))


@app.route("/health")
def health():
    db.session.execute("SELECT 1")
    return "ok", 200
