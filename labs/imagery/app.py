"""Flask entry point for the single-container Imagery reconstruction."""
from __future__ import annotations

import os
from pathlib import Path

from flask import Flask, jsonify, render_template

from api_admin import bp_admin
from api_auth import bp_auth
from api_edit import bp_edit
from api_misc import bp_misc
from api_upload import bp_upload
from config import DATA_STORE_PATH, SECRET_KEY_PATH, SYSTEM_LOG_FOLDER, UPLOAD_FOLDER
from utils import _load_data, _log_event, _save_data

app_core = Flask(__name__)
app_core.secret_key = Path(SECRET_KEY_PATH).read_text(encoding="utf-8").strip()
app_core.config["SESSION_COOKIE_HTTPONLY"] = False
app_core.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app_core.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024

app_core.register_blueprint(bp_auth)
app_core.register_blueprint(bp_upload)
app_core.register_blueprint(bp_edit)
app_core.register_blueprint(bp_admin)
app_core.register_blueprint(bp_misc)


@app_core.get("/")
def main_dashboard():
    return render_template("index.html")


@app_core.get("/login")
@app_core.get("/register")
@app_core.get("/gallery")
@app_core.get("/upload")
@app_core.get("/report_bug")
@app_core.get("/admin")
@app_core.get("/about")
def application_page():
    """Serve the single-page application for its ordinary browser routes."""
    return render_template("index.html")


@app_core.get("/healthz")
def healthcheck():
    return jsonify({"status": "ok"})


def initialize_application() -> None:
    Path(UPLOAD_FOLDER).mkdir(parents=True, exist_ok=True)
    Path(SYSTEM_LOG_FOLDER).mkdir(parents=True, exist_ok=True)
    data = _load_data()
    for collection in ("My Images", "Unsorted", "Converted", "Transformed"):
        if not any(item.get("name") == collection for item in data["image_collections"]):
            data["image_collections"].append({"name": collection})
    _save_data(data)
    for user in data["users"]:
        log_path = Path(SYSTEM_LOG_FOLDER) / f"{user['username']}.log"
        if not log_path.exists():
            log_path.write_text("[Imagery] Activity log created.\n", encoding="utf-8")


if __name__ == "__main__":
    initialize_application()
    port = int(os.environ.get("PORT", "8000"))
    app_core.run(host="0.0.0.0", port=port, debug=False, threaded=True)
