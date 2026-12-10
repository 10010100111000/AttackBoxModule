#!/usr/bin/env python3
"""Read-only validation of the immutable Artificial 1.0.0 release."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
MANIFEST = ROOT / "labs/artificial/flags/releases/1.0.0.json"
NAMES = ("web", "database", "user", "backrest_jwt", "backrest_snapshot", "root")
SECRET_NAMES = ("flask_session_key", "backrest_jwt_secret")
FLAG_RE = re.compile(r"^TTP\{[a-z2-7]{16}\}$")
SECRET_RE = re.compile(r"^TTP\{[a-z2-7]{16}\}[A-Za-z0-9]{43}$")


def main():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    flags = manifest["flags"]
    secrets = manifest["secrets"]
    assert manifest["lab"] == "artificial"
    assert manifest["version"] == "1.0.0"
    assert set(flags) == set(NAMES)
    assert set(secrets) == set(SECRET_NAMES)
    assert len(set(flags.values())) == len(NAMES)
    assert all(FLAG_RE.fullmatch(flags[name]) for name in NAMES)
    assert all(SECRET_RE.fullmatch(secrets[name]) for name in SECRET_NAMES)
    assert secrets["flask_session_key"].startswith(flags["web"])
    assert secrets["backrest_jwt_secret"].startswith(flags["backrest_jwt"])

    web_answers = re.findall(
        r'(?m)^answer: "([^"]+)"$',
        (ROOT / "challenges/artificial-web/Artificial Web.md").read_text(encoding="utf-8"),
    )
    full_answers = re.findall(
        r'(?m)^answer: "([^"]+)"$',
        (ROOT / "challenges/artificial/Artificial.md").read_text(encoding="utf-8"),
    )
    assert web_answers == [flags["web"], flags["database"]]
    assert full_answers == [flags[name] for name in NAMES]

    for name in ("database", "user", "root"):
        assert (ROOT / ("labs/artificial/flags/" + name + ".txt")).read_text(encoding="utf-8") == flags[name] + "\n"
    assert (ROOT / "labs/artificial/flags/backrest_jwt_secret.txt").read_text(encoding="utf-8") == secrets["backrest_jwt_secret"]
    supervisor = (ROOT / "labs/artificial/config/supervisord.conf").read_text(encoding="utf-8")
    assert 'FLASK_SECRET_KEY="' + secrets["flask_session_key"] + '"' in supervisor
    root_config = json.loads((ROOT / "labs/artificial/config/root-scripts-config.json").read_text(encoding="utf-8"))
    assert root_config["audit_reference"] == flags["backrest_snapshot"]
    print("PASS: immutable Artificial release, Challenge answers and real service/configuration seeds agree")


if __name__ == "__main__":
    main()
