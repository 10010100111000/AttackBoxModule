import unittest

import generate_base_release as release


class SyncFlagQuizTests(unittest.TestCase):
    def test_only_matching_flag_quiz_is_updated(self):
        source = """---
lab: base
---
~~~quiz
title: 获取 User Flag
kind: question
answer: "read the file"
~~~
~~~quiz
title: 获取 User Flag
kind: flag
answer: "TTP{olduseraaaaaaaa}"
~~~
"""
        updated = release.sync_flag_quiz(
            source,
            "获取 User Flag",
            "TTP{newuseraaaaaaaa}",
        )
        self.assertIn('kind: question\nanswer: "read the file"', updated)
        self.assertIn('kind: flag\nanswer: "TTP{newuseraaaaaaaa}"', updated)
        self.assertNotIn("TTP{olduseraaaaaaaa}", updated)

    def test_missing_flag_quiz_is_rejected(self):
        source = """---
lab: base
---
~~~quiz
title: 获取 User Flag
kind: question
answer: "read the file"
~~~
"""
        with self.assertRaises(SystemExit):
            release.sync_flag_quiz(
                source,
                "获取 User Flag",
                "TTP{newuseraaaaaaaa}",
            )

    def test_duplicate_matching_flag_quizzes_are_rejected(self):
        source = """---
lab: base
---
~~~quiz
title: 获取 User Flag
kind: flag
answer: "TTP{olduseraaaaaaaa}"
~~~
~~~quiz
title: 获取 User Flag
kind: flag
answer: "TTP{olderuseraaaaaaa}"
~~~
"""
        with self.assertRaises(SystemExit):
            release.sync_flag_quiz(
                source,
                "获取 User Flag",
                "TTP{newuseraaaaaaaa}",
            )

    def test_unclosed_quiz_is_rejected(self):
        source = """---
lab: base
---
~~~quiz
title: 获取 User Flag
kind: flag
answer: "TTP{olduseraaaaaaaa}"
"""
        with self.assertRaises(SystemExit):
            release.sync_flag_quiz(
                source,
                "获取 User Flag",
                "TTP{newuseraaaaaaaa}",
            )


if __name__ == "__main__":
    unittest.main()
