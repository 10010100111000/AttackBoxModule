#!/usr/bin/env python3
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
LAB = ROOT / "labs" / "altered"
FLAGS = LAB / "flags"

flag_files = {
    path.relative_to(FLAGS).as_posix()
    for path in FLAGS.rglob("*")
    if path.is_file()
}
expected_files = {"web.txt", "releases/0.1.0.json"}
assert flag_files == expected_files, f"Unexpected flag files: {sorted(flag_files)}"

web_flag = (FLAGS / "web.txt").read_text(encoding="utf-8").strip()
manifest = json.loads((FLAGS / "releases" / "0.1.0.json").read_text(encoding="utf-8"))
assert manifest.get("lab") == "altered", "Release manifest Lab slug differs"
assert manifest.get("version") == "0.1.0", "Release manifest version differs"
assert manifest.get("flags") == {"web": web_flag}, "Release manifest and Web Flag differ"
assert manifest.get("locations", {}).get("web") == "/var/lib/altered/web.txt"
assert manifest.get("permissions", {}).get("web") == "root:www-data 0440"

challenge = (ROOT / "challenges" / "altered" / "Altered.md").read_text(encoding="utf-8")
answer = re.search(r'(?m)^answer:\s*"([^"]+)"\s*$', challenge)
assert answer and answer.group(1) == web_flag, "Challenge answer and Web Flag differ"
assert re.search(r"(?m)^lab:\s*altered\s*$", challenge), "Challenge does not bind to labs/altered"

dockerfile = (LAB / "Dockerfile").read_text(encoding="utf-8")
exposed = re.findall(r"(?im)^EXPOSE\s+(.+)$", dockerfile)
assert exposed == ["80"], f"Docker edition must expose only TCP 80, got {exposed}"
assert not re.search(r"qemu|kvm|dirty\s*pipe|pam-wordle|openssh-server", dockerfile, re.I), (
    "Docker edition must not include QEMU, a guest kernel, SSH, PAM-Wordle or Dirty Pipe"
)

trust_proxies = (LAB / "app" / "app" / "Http" / "Middleware" / "TrustProxies.php").read_text()
csrf = (LAB / "app" / "app" / "Http" / "Middleware" / "VerifyCsrfToken.php").read_text()
profile = (LAB / "app" / "app" / "Http" / "Controllers" / "ProfileController.php").read_text()
setup = (LAB / "scripts" / "altered-setup.sh").read_text()
mysql_config = (LAB / "config" / "mysql.cnf").read_text()

assert "protected $proxies = '*';" in trust_proxies, "X-Forwarded-For trust behavior is missing"
assert "'api/resettoken'" in csrf, "The session-bound PIN endpoint must retain the observed CSRF exemption"
assert "if ($expected != $secret)" in profile, "PHP loose-comparison behavior is missing"
assert "'SELECT id, name, bio FROM users WHERE id = ' . $id" in profile, "Three-column profile SQLi is missing"
assert "GRANT FILE" in setup, "The application database account must retain MySQL FILE privilege"
assert "secure_file_priv=" in mysql_config, "MySQL file operations must remain enabled"

print("[PASS] Altered Web-only scope, single-flag contract and intended vulnerability wiring")
