"""Image transformations. The crop branch intentionally invokes a shell string."""
from __future__ import annotations

import os
import subprocess
import uuid

from flask import Blueprint, jsonify, request, session

from config import (
    ALLOWED_IMAGE_EXTENSIONS_FOR_TRANSFORM,
    ALLOWED_TRANSFORM_MIME_TYPES,
    IMAGEMAGICK_CONVERT_PATH,
    UPLOAD_FOLDER,
)
from utils import _load_data, _log_event, _save_data

bp_edit = Blueprint("bp_edit", __name__)


@bp_edit.post("/apply_visual_transform")
def apply_visual_transform():
    if not session.get("is_testuser_account"):
        return jsonify({"success": False, "message": "Feature is still in development."}), 403
    if "username" not in session:
        return jsonify({"success": False, "message": "Unauthorized. Please log in."}), 401

    request_payload = request.get_json(silent=True) or {}
    image_id = request_payload.get("imageId")
    transform_type = request_payload.get("transformType")
    params = request_payload.get("params", {})
    if not image_id or not transform_type:
        return jsonify({"success": False, "message": "Image ID and transform type are required."}), 400

    data = _load_data()
    original_image = next(
        (image for image in data["images"]
         if image["id"] == image_id and image["uploadedBy"] == session["username"]),
        None,
    )
    if not original_image:
        return jsonify({"success": False, "message": "Image not found or unauthorized to transform."}), 404
    original_filepath = os.path.join(UPLOAD_FOLDER, original_image["filename"])
    if not os.path.exists(original_filepath):
        return jsonify({"success": False, "message": "Original image file not found on server."}), 404
    if original_image.get("actual_mimetype") not in ALLOWED_TRANSFORM_MIME_TYPES:
        return jsonify({"success": False, "message": "This image type cannot be transformed."}), 400
    original_ext = original_image["filename"].rsplit(".", 1)[-1].lower()
    if original_ext not in ALLOWED_IMAGE_EXTENSIONS_FOR_TRANSFORM:
        return jsonify({"success": False, "message": "This file extension cannot be transformed."}), 400

    unique_output_filename = f"transformed_{uuid.uuid4()}.{original_ext}"
    output_filename_in_db = os.path.join("admin", "transformed", unique_output_filename)
    output_filepath = os.path.join(UPLOAD_FOLDER, output_filename_in_db)
    os.makedirs(os.path.dirname(output_filepath), exist_ok=True)

    try:
        if transform_type == "crop":
            x = str(params.get("x"))
            y = str(params.get("y"))
            width = str(params.get("width"))
            height = str(params.get("height"))
            command = f"{IMAGEMAGICK_CONVERT_PATH} {original_filepath} -crop {width}x{height}+{x}+{y} {output_filepath}"
            # This is the original vulnerable boundary: the crop string is executed by a shell.
            subprocess.run(command, capture_output=True, text=True, shell=True, check=True)
        elif transform_type == "rotate":
            degrees = str(float(params.get("degrees", 0)))
            subprocess.run([IMAGEMAGICK_CONVERT_PATH, original_filepath, "-rotate", degrees, output_filepath], capture_output=True, text=True, check=True)
        elif transform_type == "saturation":
            value = float(params.get("value", 1))
            subprocess.run([IMAGEMAGICK_CONVERT_PATH, original_filepath, "-modulate", f"100,{value * 100},100", output_filepath], capture_output=True, text=True, check=True)
        elif transform_type == "brightness":
            value = float(params.get("value", 1))
            subprocess.run([IMAGEMAGICK_CONVERT_PATH, original_filepath, "-modulate", f"{value * 100},100,100", output_filepath], capture_output=True, text=True, check=True)
        elif transform_type == "contrast":
            value = float(params.get("value", 1))
            subprocess.run([IMAGEMAGICK_CONVERT_PATH, original_filepath, "-brightness-contrast", f"0x{(value - 1) * 100}", output_filepath], capture_output=True, text=True, check=True)
        else:
            return jsonify({"success": False, "message": "Unsupported transformation type."}), 400

        transformed = dict(original_image)
        transformed.update({
            "id": str(uuid.uuid4()),
            "filename": output_filename_in_db,
            "url": f"/uploads/{output_filename_in_db}",
            "title": f"Transformed - {original_image['title']}",
            "timestamp": __import__("datetime").datetime.now().isoformat(),
            "group": "Transformed",
            "type": "transformed",
        })
        data["images"].append(transformed)
        _save_data(data)
        _log_event(session["username"], f"Transformed image {image_id} using {transform_type}.")
        return jsonify({"success": True, "message": "Image transformation completed.", "image": transformed})
    except subprocess.CalledProcessError as error:
        return jsonify({"success": False, "message": "Image transformation failed.", "detail": error.stderr[-500:]}), 400


@bp_edit.post("/delete_image")
def delete_image():
    if "username" not in session:
        return jsonify({"success": False, "message": "Please sign in first."}), 401
    payload = request.get_json(silent=True) or {}
    image_id = payload.get("imageId")
    data = _load_data()
    image = next((item for item in data["images"] if item["id"] == image_id and (item["uploadedBy"] == session["username"] or session.get("isAdmin"))), None)
    if not image:
        return jsonify({"success": False, "message": "Image not found."}), 404
    try:
        os.unlink(os.path.join(UPLOAD_FOLDER, image["filename"]))
    except FileNotFoundError:
        pass
    data["images"] = [item for item in data["images"] if item["id"] != image_id]
    _save_data(data)
    _log_event(session["username"], f"Deleted image {image_id}.")
    return jsonify({"success": True, "message": "Image deleted."})
