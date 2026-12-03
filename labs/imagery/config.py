"""Runtime paths and allowlists for the reconstructed Imagery application."""
from pathlib import Path

APP_ROOT = Path("/home/web/web")
DATA_STORE_PATH = APP_ROOT / "db.json"
UPLOAD_FOLDER = APP_ROOT / "uploads"
SYSTEM_LOG_FOLDER = APP_ROOT / "logs"
PRIVATE_RUNTIME = Path("/run/imagery")
SECRET_KEY_PATH = PRIVATE_RUNTIME / "secret.key"
IMAGEMAGICK_CONVERT_PATH = "/usr/bin/convert"
ALLOWED_IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}
ALLOWED_TRANSFORM_MIME_TYPES = {"image/png", "image/jpeg", "image/gif", "image/webp"}
ALLOWED_IMAGE_EXTENSIONS_FOR_TRANSFORM = {"png", "jpg", "jpeg"}
MAX_UPLOAD_BYTES = 8 * 1024 * 1024
