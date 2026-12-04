#!/usr/bin/env python3
import argparse
import base64
import io
import re
import urllib.error
import urllib.request
import zipfile


def request(url, data=None, headers=None):
    req = urllib.request.Request(url, data=data, headers=headers or {})
    return urllib.request.urlopen(req, timeout=10)


def multipart(field, filename, content_type, payload):
    boundary = "----TTPStruttedSmokeBoundary"
    head = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="{field}"; filename="{filename}"\r\n'
        f"Content-Type: {content_type}\r\n\r\n"
    ).encode()
    tail = f"\r\n--{boundary}--\r\n".encode()
    return boundary, head + payload + tail


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default="http://127.0.0.1:18080")
    args = parser.parse_args()
    base = args.base_url.rstrip("/")

    with request(base + "/") as response:
        home = response.read().decode("utf-8", "replace")
        assert response.status == 200 and "Your images, ready to share." in home
    for path, expected in (("/how", "How it works"), ("/about", "About Strutted")):
        with request(base + path) as response:
            page = response.read().decode("utf-8", "replace")
            assert response.status == 200 and expected in page, path

    with request(base + "/download.action") as response:
        archive = response.read()
        assert response.status == 200 and archive[:2] == b"PK"
        with zipfile.ZipFile(io.BytesIO(archive)) as bundle:
            names = set(bundle.namelist())
            assert "pom.xml" in names
            assert "src/main/resources/struts.xml" in names

    png = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jX3sAAAAASUVORK5CYII=")
    boundary, body = multipart("upload", "smoke.png", "image/png", png)
    with request(base + "/upload.action", body, {"Content-Type": f"multipart/form-data; boundary={boundary}"}) as response:
        result = response.read().decode("utf-8", "replace")
        assert response.status == 200 and "Shareable link" in result
    match = re.search(r"/s/([a-f0-9]{8})", result)
    assert match, "No share ID in upload response"

    with request(base + "/s/" + match.group(1)) as response:
        shared = response.read().decode("utf-8", "replace")
        assert response.status == 200 and "Shared image" in shared
    image_match = re.search(r'<img[^>]+src="([^"]+)"', shared)
    assert image_match, "Share page did not render the stored image"
    with request(base + "/" + image_match.group(1).lstrip("/")) as response:
        served = response.read()
        assert response.status == 200 and served == png

    bad_boundary, bad_body = multipart("upload", "not-image.jpg", "text/plain", b"not an image payload")
    with request(base + "/upload.action", bad_body, {"Content-Type": f"multipart/form-data; boundary={bad_boundary}"}) as response:
        invalid = response.read().decode("utf-8", "replace")
        assert response.status == 200 and "Only JPEG, PNG and GIF" in invalid

    try:
        request(base + "/s/00000000")
        raise AssertionError("Unknown share ID should return 404")
    except urllib.error.HTTPError as error:
        assert error.code == 404
    print("Strutted normal-business smoke: PASS")


if __name__ == "__main__":
    main()
