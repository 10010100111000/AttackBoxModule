#!/usr/bin/env python3
"""Create the real SQLite schema and seed the observed target accounts."""
import sys
from pathlib import Path

APP_DIR = Path("/home/app/app")
sys.path.insert(0, str(APP_DIR))

from app import app, db, User  # noqa: E402

ACCOUNTS = {
    "marco": "649c9d65a206a75f5abe509fe128bce5",
    "app": "a97588c0e2fa3a024876339e27aeb42e",
}

with app.app_context():
    db.create_all()
    changed = False
    for username, password_hash in ACCOUNTS.items():
        if User.query.filter_by(username=username).first() is None:
            db.session.add(User(username=username, password_hash=password_hash))
            changed = True
    if changed:
        db.session.commit()
    for username, expected in ACCOUNTS.items():
        row = User.query.filter_by(username=username).one()
        assert row.password_hash == expected
