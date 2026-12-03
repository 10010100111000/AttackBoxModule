"""Bug-report workflow used by the administrator review panel."""
import uuid
from datetime import datetime

from flask import Blueprint, jsonify, request, session

from utils import _load_data, _log_event, _save_data, _sanitize_input

bp_misc = Blueprint("bp_misc", __name__)


@bp_misc.post("/report_bug")
def report_bug():
    if "username" not in session:
        return jsonify({"success": False, "message": "Please sign in to submit a report."}), 401
    payload = request.get_json(silent=True) or request.form
    name = _sanitize_input(payload.get("name"), 120)
    details = str(payload.get("details", ""))[:5000]
    if not name or not details.strip():
        return jsonify({"success": False, "message": "A report title and details are required."}), 400
    data = _load_data()
    report = {
        "id": str(uuid.uuid4()),
        "name": name,
        "details": details,
        "reporter": session["username"],
        "reporterDisplayId": session.get("displayId", ""),
        "timestamp": datetime.now().isoformat(),
    }
    data["bug_reports"].append(report)
    _save_data(data)
    _log_event(session["username"], f"Submitted bug report: {name} (ID: {report['id']}).")
    return jsonify({"success": True, "message": "Report submitted for review.", "reportId": report["id"]})
