from flask import Flask, abort, render_template, request, send_from_directory, url_for
from pathlib import Path
from urllib.parse import urlparse, unquote
import secrets
import ftplib
import ssl
import urllib.request
import requests

app = Flask(__name__, template_folder="templates", static_folder="static")
UPLOADS = Path("/opt/forge/uploads")
FLAG_DIR = Path("/opt/forge/flags")
UPLOADS.mkdir(parents=True, exist_ok=True)
DENYLIST = ["forge.test", "127.0.0.1", "10.10.10.10", "::1", "localhost", "0.0.0.0", "[0:0:0:0:0:0:0:0]"]
ALLOWED_PUBLIC_SCHEMES = {"http", "https"}
ALLOWED_ADMIN_SCHEMES = {"http", "https", "ftp", "ftps"}
# FTPS uses explicit TLS via FTP_TLS; the FTP importer above protects the data channel with PROT P.

def is_admin_request():
    return request.host.split(":")[0].lower() == "admin.forge.test"

def image_mime(data):
    """Classify genuine picture bytes; don't interfere with text/FTP imports."""
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if data.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if data.startswith((b"GIF87a", b"GIF89a")):
        return "image/gif"
    if len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    return None


def image_gallery():
    gallery = []
    for path in UPLOADS.iterdir():
        if not path.is_file() or not path.name or path.name.startswith("."):
            continue
        try:
            with path.open("rb") as source:
                kind = image_mime(source.read(16))
            if kind:
                gallery.append((path.stat().st_mtime, path.name))
        except OSError:
            continue
    gallery.sort(reverse=True)
    return [url_for("uploaded", name=name) for _, name in gallery[:12]]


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
    if parsed.scheme == "ftps":
        if not parsed.hostname:
            raise ValueError("FTPS URL must include a host.")
        # Encrypt the control and data channels for the internal FTPS service.
        context = ssl._create_unverified_context()
        chunks = []
        with ftplib.FTP_TLS(context=context, timeout=8) as client:
            client.connect(parsed.hostname, parsed.port or 21)
            client.login(unquote(parsed.username or "anonymous"),
                         unquote(parsed.password or ""))
            client.prot_p()
            remote_path = unquote(parsed.path or "").lstrip("/")
            if not remote_path:
                raise ValueError("FTPS URL must include a file path.")
            client.retrbinary("RETR " + remote_path, chunks.append)
        return b"".join(chunks)
    with urllib.request.urlopen(url, timeout=8) as response:
        return response.read()

@app.route("/", methods=["GET"])
def index():
    return render_template("index.html", images=image_gallery())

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
            return render_template("uploaded.html", file_url=url_for("uploaded", name=name), is_image=bool(image_mime(data)))
        except Exception as exc:
            return render_template("admin_upload.html", message=str(exc)), 400
    if request.form.get("remote") == "1":
        url = request.form.get("url", "")
        if not url:
            return render_template("upload.html", message="Please provide an image URL.")
        try:
            data = fetch_public_url(url)
            name = store_response(data)
            return render_template("uploaded.html", file_url=url_for("uploaded", name=name), is_image=bool(image_mime(data)))
        except Exception as exc:
            return render_template("upload.html", message=str(exc)), 400

    uploaded_file = request.files.get("file")
    if not uploaded_file or not uploaded_file.filename:
        return render_template("upload.html", message="Choose a file or select Upload from URL.")
    data = uploaded_file.read()
    name = store_response(data)
    return render_template("uploaded.html", file_url=url_for("uploaded", name=name), is_image=bool(image_mime(data)))

@app.route("/announcements")
def announcements():
    if not is_admin_request():
        return "Only localhost is allowed!", 403
    return render_template("announcements.html", ssrf_flag=(FLAG_DIR / "ssrf.txt").read_text().strip())

@app.route("/uploads/<name>")
def uploaded(name):
    path = UPLOADS / name
    if not path.is_file():
        abort(404)
    with path.open("rb") as source:
        mime = image_mime(source.read(16)) or "application/octet-stream"
    return send_from_directory(UPLOADS, name, mimetype=mime, as_attachment=False)

@app.route("/health")
def health():
    return "ok"

@app.errorhandler(404)
def not_found(_error):
    return render_template("404.html"), 404

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, threaded=True)
