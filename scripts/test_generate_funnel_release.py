"""Regression tests for Funnel's release metadata, using synthetic fixtures."""
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import generate_funnel_release as release

HEADER = "---\nlab: funnel\n---\n"
QUESTION = '~~~quiz\nkind: question\nanswer: "example"\n~~~\n'
FLAG = '~~~quiz\nkind: flag\nanswer: "TTP{aaaaaaaaaaaaaaaa}"\n~~~\n'
REPLACEMENT = "TTP{bbbbbbbbbbbbbbbb}"


class ReleaseTests(unittest.TestCase):
    def test_only_flag_answer_is_selected(self):
        content = HEADER + QUESTION + FLAG + QUESTION
        start, end = release.flag_answer_span(content)
        self.assertEqual(content[:start] + REPLACEMENT + content[end:],
                         HEADER + QUESTION + FLAG.replace("TTP{aaaaaaaaaaaaaaaa}", REPLACEMENT) + QUESTION)

    def test_example_fence_is_not_a_quiz(self):
        content = HEADER + "~~~~text\n" + FLAG + "~~~~\n" + FLAG
        start, end = release.flag_answer_span(content)
        self.assertEqual(content[start:end], "TTP{aaaaaaaaaaaaaaaa}")
        self.assertGreater(start, content.index("~~~~\n"))

    def test_invalid_flag_cardinality(self):
        for content in (HEADER + QUESTION, HEADER + FLAG + FLAG):
            with self.subTest(content=content), self.assertRaises(ValueError):
                release.flag_answer_span(content)

    def test_duplicate_answer_is_rejected(self):
        with self.assertRaises(ValueError):
            release.flag_answer_span(HEADER + FLAG.replace("~~~\n", 'answer: "duplicate"\n~~~\n'))

    def test_legacy_backtick_fence(self):
        content = HEADER + QUESTION + FLAG.replace("~~~", chr(96) * 3)
        start, end = release.flag_answer_span(content)
        self.assertEqual(content[start:end], "TTP{aaaaaaaaaaaaaaaa}")

    def test_wrong_lab_and_unclosed_fence(self):
        for content in (HEADER.replace("funnel", "other") + FLAG, HEADER + FLAG[:-4]):
            with self.subTest(content=content), self.assertRaises(ValueError):
                release.flag_answer_span(content)

    def test_invalid_manifest_version_and_shape(self):
        with tempfile.TemporaryDirectory() as folder:
            manifest = Path(folder) / "0.1.0.json"
            for payload in ([], {"version": "0.2.0", "flag": REPLACEMENT},
                            {"version": "0.1.0", "flag": "invalid"}):
                manifest.write_text(json.dumps(payload))
                with self.subTest(payload=payload), self.assertRaises(ValueError):
                    release.read_manifest(manifest, "0.1.0")

    def test_check_and_reuse(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            manifests = root / "flags/releases"
            manifests.mkdir(parents=True)
            manifest = manifests / "0.1.0.json"
            manifest.write_text(json.dumps({"version": "0.1.0", "flag": REPLACEMENT}))
            seed = root / "flags/flag.txt"
            seed.write_text(REPLACEMENT + "\n")
            challenge = root / "Funnel.md"
            challenge.write_text(HEADER + QUESTION + FLAG.replace("TTP{aaaaaaaaaaaaaaaa}", REPLACEMENT))
            paths = (manifest, seed, challenge)
            before = [path.read_bytes() for path in paths]
            with patch.multiple(release, LAB=root, MANIFEST_DIR=manifests, CHALLENGE=challenge):
                with patch("sys.argv", ["generate", "--version", "0.1.0", "--check"]), contextlib.redirect_stdout(io.StringIO()):
                    release.main()
                self.assertEqual(before, [path.read_bytes() for path in paths])
                with patch("sys.argv", ["generate", "--version", "0.1.0"]), contextlib.redirect_stdout(io.StringIO()):
                    release.main()
                self.assertEqual(before, [path.read_bytes() for path in paths])
                seed.write_text("mismatch\n")
                with patch("sys.argv", ["generate", "--version", "0.1.0", "--check"]), self.assertRaises(SystemExit):
                    release.main()
                self.assertEqual(seed.read_text(), "mismatch\n")


if __name__ == "__main__":
    unittest.main()
