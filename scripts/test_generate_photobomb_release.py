import tempfile
import unittest
from pathlib import Path

import generate_photobomb_release as release


class SyncAnswersTests(unittest.TestCase):
    def test_only_flag_quiz_answers_are_replaced(self):
        source = """---
lab: photobomb
---
~~~quiz
title: Identify execution user
kind: question
answer: "wizard"
~~~
~~~quiz
title: User Flag
kind: flag
answer: "TTP{olduseraaaaaaaa}"
~~~
~~~quiz
title: Root Flag
kind: flag
answer: "TTP{oldrootaaaaaaaa}"
~~~
"""
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "challenge.md"
            path.write_text(source, encoding="utf-8")
            release.sync_answers(
                path,
                2,
                ["TTP{newuseraaaaaaaa}", "TTP{newrootaaaaaaaa}"],
            )
            result = path.read_text(encoding="utf-8")

        self.assertIn('answer: "wizard"', result)
        self.assertIn('answer: "TTP{newuseraaaaaaaa}"', result)
        self.assertIn('answer: "TTP{newrootaaaaaaaa}"', result)
        self.assertNotIn("TTP{olduseraaaaaaaa}", result)
        self.assertNotIn("TTP{oldrootaaaaaaaa}", result)

    def test_flag_quiz_count_is_enforced(self):
        source = """---
lab: photobomb
---
~~~quiz
title: Identify execution user
kind: question
answer: "wizard"
~~~
"""
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "challenge.md"
            path.write_text(source, encoding="utf-8")
            with self.assertRaises(SystemExit):
                release.sync_answers(path, 1, ["TTP{newuseraaaaaaaa}"])


if __name__ == "__main__":
    unittest.main()
