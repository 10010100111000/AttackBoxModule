"""Single-container SQLite configuration for the pinned upstream application."""
import os

class Config:
    SECRET_KEY = os.environ.get("LEDGER_SESSION_KEY", "ledger-lab-session-key-not-for-public-deployment")
    SQLALCHEMY_DATABASE_URI = "sqlite:////var/lib/ledger/ledger.sqlite3"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    MAIL_SERVER = "localhost"
    MAIL_PORT = 25
    MAIL_USE_TLS = False
    MAIL_USE_SSL = False
    MAIL_USERNAME = None
    MAIL_PASSWORD = None
    MAIL_DEFAULT_SENDER = None
    DEBUG = False
