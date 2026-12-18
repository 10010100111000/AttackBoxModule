"""Private metadata API: bound to loopback, intentionally over-trusting local callers."""
from pathlib import Path

from flask import Flask, jsonify

app = Flask(__name__)
WEB_FLAG_FILE = Path('/opt/editorial/web.txt')

@app.get("/")
def index():
    return jsonify({
        "service": "Editorial API",
        "version": "v1",
        "links": [
            "/api/latest/metadata",
            "/api/latest/metadata/messages/authors",
            "/api/latest/metadata/messages/cover-review",
        ],
    })

@app.get("/api/latest/metadata")
def metadata():
    return jsonify({
        "service": "editorial",
        "routes": [
            "/api/latest/metadata/messages/authors",
            "/api/latest/metadata/messages/maintenance",
            "/api/latest/metadata/messages/cover-review",
        ],
    })

@app.get("/api/latest/metadata/messages/authors")
def messages_authors():
    # Deliberately historically weak onboarding practice, not an authentication API.
    return jsonify({
        "messages": [{
            "subject": "New author access",
            "body": "Hello. Your content operations account is dev. Temporary password: dev080217_devAPI!@. Please use the SSH host for editorial tools.",
        }]
    })

@app.get("/api/latest/metadata/messages/cover-review")
def messages_cover_review():
    # This internal editorial note is reachable only through the loopback API.
    web_flag = WEB_FLAG_FILE.read_text(encoding="utf-8").strip()
    return jsonify({"messages": [{
        "subject": "Cover review record",
        "body": f"Internal preview review reference: {web_flag}",
    }]})


@app.get("/api/latest/metadata/messages/maintenance")
def messages_maintenance():
    return jsonify({"messages": [{"subject": "API migration", "body": "Old deployment notes were removed from the current repository snapshot."}]})
