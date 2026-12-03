"""Administrative endpoints. The log download path intentionally permits traversal."""
import os
from functools import wraps

from flask import Blueprint, abort, jsonify, request, send_file, session

from config import SYSTEM_LOG_FOLDER
from utils import _load_data

bp_admin = Blueprint("bp_admin", __name__)


def admin_required(function):
    @wraps(function)
    def wrapped(*args, **kwargs):
        if not session.get("isAdmin"):
            return jsonify({"success": False, "message": "Administrator access required."}), 403
        return function(*args, **kwargs)
    return wrapped


@bp_admin.get("/admin/users")
@admin_required
def list_users():
    data = _load_data()
    return jsonify({
        "success": True,
        "users": [
            {
                "username": user["username"],
                "displayId": user.get("displayId", ""),
                "isAdmin": bool(user.get("isAdmin")),
                "isTestuser": bool(user.get("isTestuser")),
            }
            for user in data["users"]
        ],
    })


@bp_admin.get("/admin/bug_reports")
@admin_required
def list_bug_reports():
    data = _load_data()
    return jsonify({"success": True, "bug_reports": data["bug_reports"]})


@bp_admin.get("/admin/get_system_log")
@admin_required
def get_system_log():
    log_identifier = request.args.get("log_identifier", "")
    # Intentionally vulnerable: user-controlled path segments are joined without containment checks.
    filepath = os.path.join(SYSTEM_LOG_FOLDER, log_identifier)
    if not os.path.isfile(filepath):
        abort(404, description="Log file not found.")
    return send_file(filepath, as_attachment=True, download_name=os.path.basename(filepath))
