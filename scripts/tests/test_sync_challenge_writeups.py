"""Regression tests for Lab -> Challenge writeup extraction."""

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "sync_challenge_writeups.py"
spec = importlib.util.spec_from_file_location("sync_challenge_writeups", SCRIPT)
sync = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sync)

SOURCE = """# Demo — complete technical writeup

<!-- TTP-WRITEUP:COMMON:BEGIN -->
## Environment

Public HTTP application; use only approved access.
<!-- TTP-WRITEUP:COMMON:END -->

<!-- TTP-WRITEUP:STAGE:BEGIN user -->
## Stage 1 — User Flag

### Observation and exploitation

Confirmed user data.

### Flag and verification

User stage verified.

### Root cause and remediation

Input was not validated.
<!-- TTP-WRITEUP:STAGE:END user -->

<!-- TTP-WRITEUP:STAGE:BEGIN root -->
## Stage 2 — Root Flag

### Observation and exploitation

Privilege was elevated.

### Flag and verification

Root stage verified.

### Root cause and remediation

Permission boundary was faulty.
![Scheme](images/example.png)
<!-- TTP-WRITEUP:STAGE:END root -->

## Lab-only appendix

Not copied.
"""


class SyncWriteupTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        lab = self.root / "labs" / "demo"
        lab.mkdir(parents=True)
        (lab / "writeup.md").write_text(SOURCE, encoding="utf-8")
        (lab / "images").mkdir()
        (lab / "images" / "example.png").write_bytes(b"image bytes")
        manifest = {
            "schema_version": 1,
            "challenges": {"web-only": ["user"], "all-stages": ["user", "root"]},
        }
        (lab / "writeup-challenges.json").write_text(json.dumps(manifest), encoding="utf-8")
        for slug, title in [("web-only", "Web 专项"), ("all-stages", "综合挑战")]:
            folder = self.root / "challenges" / slug
            folder.mkdir(parents=True)
            (folder / (title + ".md")).write_text(
                "---\nlab: demo\n---\n\nPlayer-facing task.\n", encoding="utf-8"
            )

    def test_single_and_cumulative_challenges(self):
        paths = sync.sync_lab(self.root, "demo")
        self.assertEqual(len(paths), 2)
        web = (self.root / "challenges" / "web-only" / "writeup.md").read_text(
            encoding="utf-8"
        )
        full = (self.root / "challenges" / "all-stages" / "writeup.md").read_text(
            encoding="utf-8"
        )
        self.assertIn("# Web 专项 — 官方题解", web)
        self.assertIn("User stage verified.", web)
        self.assertNotIn("Root stage verified.", web)
        self.assertIn("Root stage verified.", full)
        self.assertNotIn("Not copied.", full)
        self.assertTrue(full.index("User stage verified.") < full.index("Root stage verified."))
        self.assertEqual(
            (self.root / "challenges" / "all-stages" / "images" / "example.png").read_bytes(),
            b"image bytes",
        )
        sync.sync_lab(self.root, "demo", check=True)

    def test_check_detects_drift(self):
        sync.sync_lab(self.root, "demo")
        output = self.root / "challenges" / "web-only" / "writeup.md"
        output.write_text(output.read_text(encoding="utf-8") + "changed", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "out of sync"):
            sync.sync_lab(self.root, "demo", check=True)

    def test_rejects_unmanaged_existing_writeup(self):
        output = self.root / "challenges" / "web-only" / "writeup.md"
        output.write_text("# Hand-written article\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "existing hand-written"):
            sync.sync_lab(self.root, "demo")

    def test_rejects_unknown_or_reordered_stages(self):
        manifest = self.root / "labs" / "demo" / "writeup-challenges.json"
        data = json.loads(manifest.read_text(encoding="utf-8"))
        data["challenges"]["all-stages"] = ["root", "user"]
        manifest.write_text(json.dumps(data), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "follow Lab writeup order"):
            sync.sync_lab(self.root, "demo")
        data["challenges"]["all-stages"] = ["unknown"]
        manifest.write_text(json.dumps(data), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "unknown stages"):
            sync.sync_lab(self.root, "demo")

    def test_rejects_different_lab_binding(self):
        document = self.root / "challenges" / "web-only" / "Web 专项.md"
        document.write_text("---\nlab: other\n---\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "lab must be"):
            sync.sync_lab(self.root, "demo")

    def test_rejects_missing_stage_end(self):
        source = self.root / "labs" / "demo" / "writeup.md"
        source.write_text(SOURCE.replace("<!-- TTP-WRITEUP:STAGE:END root -->", ""), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Unclosed"):
            sync.sync_lab(self.root, "demo")

    def test_image_sync_is_checked(self):
        sync.sync_lab(self.root, "demo")
        img = self.root / "challenges" / "all-stages" / "images" / "example.png"
        img.write_bytes(b"tampered")
        with self.assertRaisesRegex(ValueError, "out of sync"):
            sync.sync_lab(self.root, "demo", check=True)

if __name__ == "__main__":
    unittest.main()
