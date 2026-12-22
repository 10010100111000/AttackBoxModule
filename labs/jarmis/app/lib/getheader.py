import socket
from urllib.parse import unquote_to_bytes, urlparse
import requests
from requests.adapters import BaseAdapter
from requests.models import Response
from requests.structures import CaseInsensitiveDict

class GopherAdapter(BaseAdapter):
    def send(self, request, **kwargs):
        parsed = urlparse(request.url)
        if parsed.scheme != "gopher" or not parsed.hostname:
            raise requests.exceptions.InvalidURL(request.url)
        selector = parsed.path or ""
        selector = selector[2:] if selector.startswith("/_") else selector.lstrip("/")
        payload = unquote_to_bytes(selector) + b"\r\n"
        timeout = kwargs.get("timeout", 20)
        if isinstance(timeout, tuple):
            timeout = timeout[0] or 20
        timeout = timeout or 20
        raw = bytearray()
        with socket.create_connection((parsed.hostname, parsed.port or 70), timeout=timeout) as sock:
            sock.settimeout(timeout)
            sock.sendall(payload)
            expected, header_end = None, -1
            while len(raw) < 2 * 1024 * 1024:
                try:
                    chunk = sock.recv(65536)
                except socket.timeout:
                    break
                if not chunk:
                    break
                raw.extend(chunk)
                if header_end < 0:
                    header_end = raw.find(b"\r\n\r\n")
                    if header_end >= 0:
                        for line in bytes(raw[:header_end]).split(b"\r\n")[1:]:
                            if line.lower().startswith(b"content-length:"):
                                try:
                                    expected = int(line.split(b":", 1)[1].strip())
                                except ValueError:
                                    expected = None
                                break
                if expected is not None and header_end >= 0 and len(raw) >= header_end + 4 + expected:
                    break
        response = Response()
        response.status_code, response.reason = 200, "OK"
        response.headers = CaseInsensitiveDict()
        response.url, response.request, response.encoding = request.url, request, "utf-8"
        header, separator, body = bytes(raw).partition(b"\r\n\r\n")
        if separator:
            lines = header.split(b"\r\n")
            if lines and lines[0].startswith(b"HTTP/"):
                parts = lines[0].decode("latin-1", "replace").split(" ", 2)
                if len(parts) > 1 and parts[1].isdigit():
                    response.status_code = int(parts[1])
                if len(parts) > 2:
                    response.reason = parts[2]
                lines = lines[1:]
            for line in lines:
                if b":" in line:
                    name, value = line.split(b":", 1)
                    response.headers[name.decode("latin-1", "replace").strip()] = value.decode("latin-1", "replace").strip()
            response._content = body
        else:
            response._content = bytes(raw)
        response._content_consumed = True
        return response

    def close(self):
        return None

def get_header(url):
    malicious = 0
    session = requests.Session()
    session.mount("gopher:", GopherAdapter())
    session.headers.update({"User-Agent": "curl/7.74.0"})
    response = session.get("https://" + url, verify=False, timeout=30)
    assert response.status_code == 200
    for marker in ["gophish", "Apache"]:
        if marker in str(response.headers):
            malicious = 1
    try:
        return response.headers["server"], malicious
    except Exception:
        return "", 0
