#!/usr/bin/env python3
import ftplib

ftp = ftplib.FTP()
ftp.connect("127.0.0.1", 2121, timeout=4)
ftp.login("anonymous", "anonymous@example.invalid")
try:
    ftp.nlst()
except (OSError, EOFError, ftplib.error_temp):
    print("PASS: anonymous FTP control login works; passive listing is unavailable as in the reference.")
else:
    raise SystemExit("FAIL: passive FTP listing unexpectedly succeeded.")
finally:
    try:
        ftp.quit()
    except Exception:
        pass
