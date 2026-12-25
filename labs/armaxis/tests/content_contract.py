import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXPECTED_FLAG = "TTP{armaxis_web_mailbox_9c41d7e2}"

SOURCE_BLOBS = {
    "Dockerfile": "498528eaab5799b572e6cb8a9fd5fe9404948fb7",
    "build-docker.sh": "fd1c5aa6f23f27bcbeea07cdc77a8f3cd30d4883",
    "challenge/database.js": "10996f876c051bded1c68e43416cecf46edac76a",
    "challenge/index.js": "c6093ca73c65fa7e8934678c011a49e95612b38d",
    "challenge/markdown.js": "ab7d6aa28c2f0b529161e481cf5b75884e658b2f",
    "challenge/package.json": "03eead2cb7a1cdd035b4bc8430a5880bb3eca1be",
    "challenge/routes/index.js": "b3d3b84ae0db18201c4431075e93a33b0b2e53b7",
    "challenge/static/bootstrap.min.css": "99071612933e017429150578fece10bd0da08cdf",
    "challenge/static/style.css": "5d86405b2cb527c80c9b8da59416e76eade29793",
    "challenge/utils.js": "e87101d814932642a21b55a147da147145d2c995",
    "challenge/views/dispatch-weapon.html": "6352b1ab4bbb82a0d4ddd5398bad219d923be0f2",
    "challenge/views/index.html": "2cba424c0254a9bb52aa180b9b76de3738d1c2ce",
    "challenge/views/layout.html": "2de9d05f9ba1eac4c873ee8e18f266c9f4b4dc86",
    "challenge/views/reset-password.html": "30dbd3a7f9ad1f4da1d0a5218b60b5cd80714c5d",
    "challenge/views/weapons.html": "709adf8ae48887f0e38b608cb826bb4239275309",
    "config/supervisord.conf": "70075f6fabee7a00df6b6557bdf45ccd787541cd",
    "email-app/index.js": "d0343a13d802af54725729a29dc47fb2790412f8",
    "email-app/package.json": "701b92c3a0952bb66b37d5299141cd97e9408e46",
    "email-app/routes/index.js": "897e0115e12864c14f8cb9defce0d430f0ab27b7",
    "email-app/static/css/bootstrap.min.css": "2ce4b63213ea9e8f312d89ef22a99b344ae3e4df",
    "email-app/static/images/LaughtPepe.gif": "637763d25cb89fa44967584325cdfb0bc05f9df1",
    "email-app/views/home.html": "57aebb7f2ba7fc9633042de3d2cef4f87e746efd",
    "flag.txt": "cbfe6aa6806be27475f94c35ce3c3e12d803ffa2",
}


def git_blob_sha(data: bytes) -> str:
    header = f"blob {len(data)}\0".encode()
    return hashlib.sha1(header + data).hexdigest()


def main() -> None:
    upstream = ROOT / "upstream/web_armaxis"
    for relative, expected in SOURCE_BLOBS.items():
        path = upstream / relative
        assert path.is_file(), f"missing upstream file: {relative}"
        actual = git_blob_sha(path.read_bytes())
        assert actual == expected, f"upstream file changed: {relative} ({actual})"

    flag = (ROOT / "flags/web.txt").read_text().strip()
    manifest = json.loads((ROOT / "flags/manifest.json").read_text())
    release = json.loads((ROOT / "flags/releases/1.0.0.json").read_text())
    dockerfile = (ROOT / "Dockerfile").read_text()
    challenge = (ROOT.parent.parent / "challenges/armaxis/Armaxis.md").read_text()

    assert flag == EXPECTED_FLAG
    assert manifest["lab"] == "armaxis"
    assert manifest["flags"] == [{"id": "web", "value": EXPECTED_FLAG, "location": "/flag.txt"}]
    assert release["flags"] == [{"id": "web", "value": EXPECTED_FLAG, "location": "/flag.txt"}]
    assert "upstream/web_armaxis/challenge/" in dockerfile
    assert "upstream/web_armaxis/email-app/" in dockerfile
    assert "MailHog/releases/download/v1.0.1/MailHog_linux_amd64" in dockerfile
    assert "vendor/bootstrap-5.3.0/bootstrap.bundle.min.js" in dockerfile
    assert "COPY scripts/healthcheck.js /healthcheck.js" in dockerfile
    assert 'ENTRYPOINT ["/usr/local/bin/armaxis-entrypoint"]' in dockerfile
    entrypoint = (ROOT / "scripts/entrypoint.sh").read_text()
    assert "exec supervisord" in entrypoint
    assert "htpasswd -nbBC 10 test" in entrypoint
    assert "/static/bootstrap.bundle.min.js" in dockerfile
    bootstrap = ROOT / "vendor/bootstrap-5.3.0/bootstrap.bundle.min.js"
    assert git_blob_sha(bootstrap.read_bytes()) == "fe19d88aeb7277028a2265b9ed06ab8f1bd29fe1"
    assert "admin@armaxis\\.htb/admin@armaxis.ttp" in dockerfile
    assert "test@email\\.htb/test@armaxis.ttp" in dockerfile
    assert EXPECTED_FLAG in challenge
    assert "chmod 0400 /flag.txt" in dockerfile

    print(f"PASS: {len(SOURCE_BLOBS)} upstream Git blobs unchanged; Flag and Docker adaptation contract valid.")


if __name__ == "__main__":
    main()
