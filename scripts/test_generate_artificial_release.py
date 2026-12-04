#!/usr/bin/env python3
"""Offline tests for Artificial's six-stage versioned Flag generator."""
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SOURCE = Path(__file__).with_name("generate_artificial_release.py")
NAMES = ("web", "database", "user", "backrest_jwt", "backrest_snapshot", "root")
SECRET_NAMES = ("flask_session_key", "backrest_jwt_secret")


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.flags = self.root / "labs/artificial/flags"
        self.flags.mkdir(parents=True)
        self.script = self.root / "scripts/generate_artificial_release.py"
        self.script.parent.mkdir()
        shutil.copyfile(SOURCE, self.script)
        self.supervisor = self.root / "labs/artificial/config/supervisord.conf"
        self.supervisor.parent.mkdir(parents=True)
        self.supervisor.write_text('[program:flask]\nenvironment=HOME="/home/app"\n')
        self.web = self.root / "challenges/artificial-web/Artificial Web.md"
        self.full = self.root / "challenges/artificial/Artificial.md"
        for path, count in ((self.web, 2), (self.full, 6)):
            path.parent.mkdir(parents=True)
            path.write_text("\n".join(f'answer: "placeholder_{i}"' for i in range(count)) + "\n")

    def run_generator(self, version, ok=True):
        result = subprocess.run([sys.executable, str(self.script), "--version", version],
                                capture_output=True, text=True)
        if ok:
            self.assertEqual(result.returncode, 0, result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0)
        return result

    def snapshot(self):
        return {str(p.relative_to(self.root)): p.read_bytes()
                for p in self.root.rglob("*") if p.is_file()}

    def verify_release(self, version):
        path = self.flags / "releases" / (version + ".json")
        manifest = json.loads(path.read_text())
        self.assertEqual(manifest["version"], version)
        values = manifest["flags"]
        secrets_map = manifest["secrets"]
        self.assertEqual(set(values), set(NAMES))
        self.assertEqual(set(secrets_map), set(SECRET_NAMES))
        self.assertEqual(len(set(values.values())), len(NAMES))
        for name in NAMES:
            self.assertRegex(values[name], r"^TTP\{[a-z2-7]{16}\}$")
        for name in SECRET_NAMES:
            self.assertEqual(len(secrets_map[name]), 64)
            self.assertRegex(secrets_map[name], r"^TTP\{[a-z2-7]{16}\}[A-Za-z0-9]{43}$")
        self.assertTrue(secrets_map["flask_session_key"].startswith(values["web"]))
        self.assertTrue(secrets_map["backrest_jwt_secret"].startswith(values["backrest_jwt"]))
        for name in ("database", "user", "root"):
            self.assertEqual((self.flags / (name + ".txt")).read_text(), values[name] + "\n")
        self.assertEqual((self.flags / "backrest_jwt_secret.txt").read_text(), secrets_map["backrest_jwt_secret"])
        self.assertIn('FLASK_SECRET_KEY="' + secrets_map["flask_session_key"] + '"',
                      self.supervisor.read_text())
        root_config = json.loads((self.root / "labs/artificial/config/root-scripts-config.json").read_text())
        self.assertEqual(root_config["audit_reference"], values["backrest_snapshot"])
        answers = lambda p: re.findall(r'(?m)^answer: "([^"]+)"$', p.read_text())
        self.assertEqual(answers(self.web), [values["web"], values["database"]])
        self.assertEqual(answers(self.full), [values[name] for name in NAMES])
        return values

    def test_same_version_is_idempotent(self):
        self.run_generator("1.0.0")
        self.verify_release("1.0.0")
        before = self.snapshot()
        self.run_generator("1.0.0")
        self.assertEqual(before, self.snapshot())

    def test_new_version_preserves_previous_manifest(self):
        self.run_generator("1.0.0")
        old = self.verify_release("1.0.0")
        manifest = self.flags / "releases/1.0.0.json"
        before = manifest.read_bytes()
        self.run_generator("1.0.1")
        new = self.verify_release("1.0.1")
        self.assertTrue(set(old.values()).isdisjoint(new.values()))
        self.assertEqual(before, manifest.read_bytes())

    def test_invalid_version_does_not_write(self):
        before = self.snapshot()
        self.run_generator("../bad", ok=False)
        self.assertEqual(before, self.snapshot())

    def test_invalid_challenge_does_not_write(self):
        self.full.write_text('answer: "incomplete"\n')
        before = self.snapshot()
        self.run_generator("1.0.0", ok=False)
        self.assertEqual(before, self.snapshot())

    def test_invalid_existing_manifest_does_not_write(self):
        self.run_generator("1.0.0")
        manifest = self.flags / "releases/1.0.0.json"
        data = json.loads(manifest.read_text())
        data["flags"]["root"] = data["flags"]["web"]
        manifest.write_text(json.dumps(data))
        before = self.snapshot()
        self.run_generator("1.0.0", ok=False)
        self.assertEqual(before, self.snapshot())


if __name__ == "__main__":
    unittest.main(verbosity=2)
