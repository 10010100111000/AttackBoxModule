"""Authentication endpoints for the Image Gallery."""
from flask import Blueprint, jsonify, request, session

from utils import _generate_display_id, _hash_password, _load_data, _log_event, _save_data, _sanitize_input

bp_auth = Blueprint("bp_auth", __name__)


@bp_auth.post("/register")
def register():
    payload = request.get_json(silent=True) or request.form
    username = _sanitize_input(payload.get("username"), 120).lower()
    password = str(payload.get("password", ""))
    if "@" not in username or len(password) < 8:
        return jsonify({"success": False, "message": "Enter a valid email address and a password of at least 8 characters."}), 400
    data = _load_data()
    if any(user["username"] == username for user in data["users"]):
        return jsonify({"success": False, "message": "An account with that email already exists."}), 409
    user = {
        "username": username,
        "password": _hash_password(password),
        "isAdmin": False,
        "isTestuser": False,
        "displayId": _generate_display_id(),
        "failed_login_attempts": 0,
        "locked_until": None,
    }
    data["users"].append(user)
    _save_data(data)
    _log_event(username, "Registered successfully.")
    return jsonify({"success": True, "message": "Account created. You can now sign in."})


@bp_auth.post("/login")
def login():
    payload = request.get_json(silent=True) or request.form
    username = _sanitize_input(payload.get("username"), 120).lower()
    password = str(payload.get("password", ""))
    data = _load_data()
    user = next((item for item in data["users"] if item["username"] == username), None)
    if not user or user.get("password") != _hash_password(password):
        return jsonify({"success": False, "message": "Invalid email or password."}), 401
    session.clear()
    session["username"] = user["username"]
    session["displayId"] = user.get("displayId", "")
    session["isAdmin"] = bool(user.get("isAdmin"))
    session["is_testuser_account"] = bool(user.get("isTestuser"))
    session["is_impersonating_testuser"] = False
    _log_event(username, "Logged in successfully.")
    return jsonify({
        "success": True,
        "message": "Signed in successfully.",
        "user": {
            "username": user["username"],
            "displayId": user.get("displayId", ""),
            "isAdmin": bool(user.get("isAdmin")),
            "isTestuser": bool(user.get("isTestuser")),
        },
    })


@bp_auth.post("/logout")
def logout():
    username = session.get("username")
    if username:
        _log_event(username, "Logged out successfully.")
    session.clear()
    return jsonify({"success": True, "message": "Signed out."})


@bp_auth.get("/auth_status")
def auth_status():
    username = session.get("username")
    return jsonify({
        "success": True,
        "loggedIn": bool(username),
        "username": username,
        "displayId": session.get("displayId"),
        "isAdmin": bool(session.get("isAdmin")),
        "isTestuser": bool(session.get("is_testuser_account")),
    })
