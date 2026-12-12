import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import generate_underpass_release as release


USER = "TTP{aaaaaaaaaaaaaaaa}"
ROOT = "TTP{bbbbbbbbbbbbbbbb}"
FLAGS = {"user": USER, "root": ROOT}


class FlagSyncTests(unittest.TestCase):
    def test_only_flag_quiz_answers_are_updated(self):
        source = """---
category: Linux Fundamentals
tags:
  - SSH
summary: Example
level: easy
lab: underpass
---
~~~quiz
title: Identify the account
kind: question
prompt: |
  Which account is shown?
answer: "svcMosh"
match: trim
hint: Inspect the account listing.
~~~
~~~quiz
title: User Flag
kind: flag
prompt: |
  Submit the User Flag.
answer: "TTP{olduseraaaaaaaa}"
match: trim
hint: Read the account's flag.
~~~
"""
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "challenge.md"
            path.write_text(source, encoding="utf-8")
            release.sync_answers(path, ("user",), FLAGS)
            result = path.read_text(encoding="utf-8")

        self.assertIn('answer: "svcMosh"', result)
        self.assertIn(f'answer: "{USER}"', result)
        self.assertNotIn("TTP{olduseraaaaaaaa}", result)

    def test_flag_quiz_count_is_enforced(self):
        source = """---
lab: underpass
---
~~~quiz
title: Identify the account
kind: question
answer: "svcMosh"
~~~
"""
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "challenge.md"
            path.write_text(source, encoding="utf-8")
            with self.assertRaises(SystemExit):
                release.sync_answers(path, ("user",), FLAGS)

    def test_wrong_lab_binding_is_rejected(self):
        source = """---
lab: another-lab
---
~~~quiz
kind: flag
answer: "TTP{olduseraaaaaaaa}"
~~~
"""
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "challenge.md"
            path.write_text(source, encoding="utf-8")
            with self.assertRaises(SystemExit):
                release.sync_answers(path, ("user",), FLAGS)

    def test_release_flag_format_and_uniqueness(self):
        release.validate_flags(FLAGS)
        with self.assertRaises(SystemExit):
            release.validate_flags({"user": USER, "root": USER})
        with self.assertRaises(SystemExit):
            release.validate_flags({"user": "not-a-flag", "root": ROOT})


if __name__ == "__main__":
    unittest.main()
