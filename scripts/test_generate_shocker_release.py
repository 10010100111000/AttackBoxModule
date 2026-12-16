"""Regression tests using synthetic Shocker metadata, not a live target."""
import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import generate_shocker_release as release

HEADER = "---\nlab: shocker\n---\n"
QUESTION = '~~~quiz\nkind: question\nanswer: "example"\n~~~\n'
FLAG = '~~~quiz\nkind: flag\nanswer: "TTP{aaaaaaaaaaaaaaaa}"\n~~~\n'
OTHER = "TTP{bbbbbbbbbbbbbbbb}"


class ReleaseTests(unittest.TestCase):
    def test_interleaved_questions_are_unchanged(self):
        source = HEADER + QUESTION + FLAG + QUESTION + FLAG
        expected = HEADER + QUESTION + FLAG.replace("TTP{aaaaaaaaaaaaaaaa}", OTHER) + QUESTION + FLAG
        self.assertEqual(release.replace_flag_answers(source, [OTHER, "TTP{aaaaaaaaaaaaaaaa}"]), expected)

    def test_progressive_challenge_flag_mappings(self):
        self.assertEqual(release.CHALLENGES["integrated"][1], ["user", "root"])
        self.assertEqual(release.CHALLENGES["shellshock"][1], ["user"])
        self.assertEqual(release.CHALLENGES["sudo"][1], ["user", "root"])

    def test_code_example_not_treated_as_quiz(self):
        example = "~~~~text\n" + FLAG + "~~~~\n"
        source = HEADER + example + FLAG
        self.assertEqual(release.replace_flag_answers(source, [OTHER]),
                         HEADER + example + FLAG.replace("TTP{aaaaaaaaaaaaaaaa}", OTHER))

    def test_backtick_fences(self):
        source = HEADER + QUESTION + FLAG.replace("~~~", chr(96) * 3)
        spans = release.flag_answer_spans(source, 1)
        self.assertEqual(source[slice(*spans[0])], "TTP{aaaaaaaaaaaaaaaa}")

    def test_bad_flag_counts_and_structure(self):
        invalid = [
            HEADER + QUESTION,
            HEADER + FLAG + FLAG,
            HEADER.replace("shocker", "another") + FLAG,
            HEADER + FLAG[:-4],
            HEADER + FLAG.replace("kind: flag\n", ""),
            HEADER + FLAG.replace("kind: flag", "kind: flag\nkind: question"),
            HEADER + FLAG.replace("~~~\n", 'answer: "duplicate"\n~~~\n'),
        ]
        for source in invalid:
            with self.subTest(source=source), self.assertRaises(ValueError):
                release.flag_answer_spans(source, 1)

    def test_binding_normalization(self):
        self.assertEqual(release.lab_binding('---\nlab: "./labs/shocker"\n---\n'), "shocker")


    def test_release_check_and_reuse_are_read_only_for_unchanged_data(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            flags = root / "labs/shocker/flags"
            manifests = flags / "releases"
            manifests.mkdir(parents=True)
            version = "0.1.0"
            user = "TTP{aaaaaaaaaaaaaaaa}"
            admin = "TTP{bbbbbbbbbbbbbbbb}"
            manifest = manifests / f"{version}.json"
            manifest.write_text(json.dumps({
                "version": version, "format": "TTP{16-lowercase-base32}",
                "flags": {"user": user, "root": admin}
            }))
            (flags / "user.txt").write_text(user + "\n")
            (flags / "root.txt").write_text(admin + "\n")
            header = (
                "---\ncategory: Web Security\ntags:\n  - Command Injection\n"
                "summary: Example\nlevel: easy\nlab: shocker\n---\n"
            )
            mapping = {}
            paths = [manifest, flags / "user.txt", flags / "root.txt"]
            for slug, names in (("integrated", ["user", "root"]),
                                ("web", ["user"]), ("maintenance", ["root"])):
                path = root / "challenges" / slug / "Challenge.md"
                path.parent.mkdir(parents=True)
                path.with_name("writeup.md").write_text("# Example\n")
                values = {"user": user, "root": admin}
                content = header + QUESTION
                for name in names:
                    content += FLAG.replace(user, values[name]) + QUESTION
                path.write_text(content)
                mapping[slug] = (path, names)
                paths.append(path)
            before = {path: path.read_bytes() for path in paths}
            with patch.multiple(release, ROOT=root, FLAG_DIR=flags,
                                MANIFEST_DIR=manifests, CHALLENGES=mapping):
                with contextlib.redirect_stdout(io.StringIO()):
                    release.check_release(version)
                    self.assertEqual(before, {path: path.read_bytes() for path in paths})
                    with patch("sys.argv", ["generate", "--version", version]):
                        release.main()
                        release.main()
                    self.assertEqual(before, {path: path.read_bytes() for path in paths})
                (flags / "user.txt").write_text("mismatch\n")
                with self.assertRaises(ValueError):
                    release.check_release(version)
                self.assertEqual((flags / "user.txt").read_text(), "mismatch\n")


if __name__ == "__main__":
    unittest.main()
