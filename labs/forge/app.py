from flask import Flask, render_template, request, send_from_directory, url_for
from pathlib import Path
from urllib.parse import urlparse
import secrets
import urllib.request
import requests

app = Flask(__name__, template_folder="templates", static_folder="static")
UPLOADS = Path("/opt/forge/uploads")
FLAG_DIR = Path("/opt/forge/flags")
UPLOADS.mkdir(parents=True, exist_ok=True)
DENYLIST = ["forge.test", "127.0.0.1", "10.10.10.10", "::1", "localhost", "0.0.0.0", "[0:0:0:0:0:0:0:0]"]
ALLOWED_PUBLIC_SCHEMES = {"http", "https"}
ALLOWED_ADMIN_SCHEMES = {"http", "https", "ftp", "ftps"}

def is_admin_request():
    return request.host.split(":")[0].lower() == "admin.forge.test"

def store_response(data):
    name = secrets.token_urlsafe(18)
    (UPLOADS / name).write_bytes(data)
    return name

def fetch_public_url(url):
    parsed = urlparse(url)
    if parsed.scheme not in ALLOWED_PUBLIC_SCHEMES:
        raise ValueError("Only HTTP and HTTPS URLs are supported.")
    if any(item in url for item in DENYLIST):
        raise ValueError("URL contains a blacklisted address!")
    response = requests.get(url, timeout=8, allow_redirects=True)
    response.raise_for_status()
    return response.content

def fetch_admin_url(url):
    parsed = urlparse(url)
    if parsed.scheme not in ALLOWED_ADMIN_SCHEMES:
        raise ValueError("Unsupported protocol.")
    with urllib.request.urlopen(url, timeout=8) as response:
        return response.read()

@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")

@app.route("/upload", methods=["GET", "POST"])
def upload():
    if request.method == "GET":
        if is_admin_request():
            url = request.args.get("u")
            if url:
                try:
                    data = fetch_admin_url(url)
                    return data, 200, {"Content-Type": "text/plain; charset=utf-8"}
                except Exception as exc:
                    return render_template("admin_upload.html", message=str(exc)), 400
            return render_template("admin_upload.html")
        return render_template("upload.html")
    if is_admin_request():
        url = request.args.get("u") or request.form.get("u") or request.form.get("url")
        if not url:
            return render_template("admin_upload.html", message="Provide a URL.")
        try:
            data = fetch_admin_url(url)
            name = store_response(data)
            return render_template("uploaded.html", file_url=url_for("uploaded", name=name))
        except Exception as exc:
            return render_template("admin_upload.html", message=str(exc)), 400
    if request.form.get("remote") == "1":
        url = request.form.get("url", "")
        if not url:
            return render_template("upload.html", message="Please provide an image URL.")
        try:
            data = fetch_public_url(url)
            name = store_response(data)
            return render_template("uploaded.html", file_url=url_for("uploaded", name=name))
        except Exception as exc:
            return render_template("upload.html", message=str(exc)), 400

    uploaded_file = request.files.get("file")
    if not uploaded_file or not uploaded_file.filename:
        return render_template("upload.html", message="Choose a file or select Upload from URL.")
    name = store_response(uploaded_file.read())
    return render_template("uploaded.html", file_url=url_for("uploaded", name=name))

@app.route("/announcements")
def announcements():
    if not is_admin_request():
        return "Only localhost is allowed!", 403
    return render_template("announcements.html", ssrf_flag=(FLAG_DIR / "ssrf.txt").read_text().strip())

@app.route("/uploads/<name>")
def uploaded(name):
    return send_from_directory(UPLOADS, name, mimetype="image/jpeg", as_attachment=False)

@app.route("/health")
def health():
    return "ok"

@app.errorhandler(404)
def not_found(_error):
    return render_template("404.html"), 404

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, threaded=True)
