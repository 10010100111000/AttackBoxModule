"""Image upload, gallery listing and ordinary image retrieval."""
from __future__ import annotations

import os
import uuid
from datetime import datetime

from flask import Blueprint, jsonify, request, send_from_directory, session

from config import ALLOWED_IMAGE_EXTENSIONS, MAX_UPLOAD_BYTES, UPLOAD_FOLDER
from utils import _load_data, _log_event, _save_data, get_file_mimetype, _sanitize_input

bp_upload = Blueprint("bp_upload", __name__)


def _require_login():
    if "username" not in session:
        return jsonify({"success": False, "message": "Please sign in first."}), 401
    return None


@bp_upload.post("/upload_image")
def upload_image():
    denied = _require_login()
    if denied:
        return denied
    uploaded = request.files.get("image")
    if uploaded is None or not uploaded.filename:
        return jsonify({"success": False, "message": "Choose an image to upload."}), 400
    extension = uploaded.filename.rsplit(".", 1)[-1].lower() if "." in uploaded.filename else ""
    if extension not in ALLOWED_IMAGE_EXTENSIONS:
        return jsonify({"success": False, "message": "Unsupported image extension."}), 400
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    image_id = str(uuid.uuid4())
    safe_original = os.path.basename(uploaded.filename).replace(" ", "_")[:100]
    filename = f"{uuid.uuid4()}_{safe_original}"
    destination = os.path.join(UPLOAD_FOLDER, filename)
    uploaded.save(destination)
    if os.path.getsize(destination) > MAX_UPLOAD_BYTES:
        os.unlink(destination)
        return jsonify({"success": False, "message": "Image exceeds the 8 MiB upload limit."}), 413
    try:
        mimetype = get_file_mimetype(destination)
    except Exception:
        os.unlink(destination)
        return jsonify({"success": False, "message": "The uploaded file is not a readable image."}), 400
    if not mimetype.startswith("image/"):
        os.unlink(destination)
        return jsonify({"success": False, "message": "The uploaded file is not a supported image."}), 400

    data = _load_data()
    image = {
        "id": image_id,
        "filename": filename,
        "url": f"/uploads/{filename}",
        "title": _sanitize_input(request.form.get("title") or safe_original, 120),
        "description": _sanitize_input(request.form.get("description"), 500),
        "timestamp": datetime.now().isoformat(),
        "uploadedBy": session["username"],
        "uploadedByDisplayId": session.get("displayId", ""),
        "group": _sanitize_input(request.form.get("group") or "My Images", 80),
        "type": "original",
        "actual_mimetype": mimetype,
    }
    data["images"].append(image)
    _save_data(data)
    _log_event(session["username"], f"Uploaded image: {safe_original} (ID: {image_id}) to group '{image['group']}'.")
    return jsonify({"success": True, "message": "Image uploaded.", "image": image})


@bp_upload.get("/images")
def list_images():
    denied = _require_login()
    if denied:
        return denied
    data = _load_data()
    username = session["username"]
    if session.get("isAdmin"):
        images = data["images"]
    else:
        images = [image for image in data["images"] if image.get("uploadedBy") == username]
    return jsonify({"success": True, "images": images, "collections": data["image_collections"]})


@bp_upload.get("/uploads/<path:filename>")
def uploaded_file(filename):
    return send_from_directory(UPLOAD_FOLDER, filename, as_attachment=False)
