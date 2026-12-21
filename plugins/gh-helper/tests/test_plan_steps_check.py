import json
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).parents[1] / "hooks"))
from plan_steps_check import open_steps, refs  # noqa: E402

BODY = """## Plan
- [x] done step
- [X] done too
- [x] ~~dropped step~~ (dropped: not needed)
- [ ] open step
* [ ] star step
1. [ ] numbered step
  - [ ] nested step
- [ ]no space is not a checkbox
-[ ] not a list item

```markdown
- [ ] in a fence
~~~
- [ ] still in the fence (a tilde line does not close a backtick fence)
```

~~~
- [ ] in a tilde fence
~~~
"""


class OpenSteps(unittest.TestCase):
    def test_body(self):
        self.assertEqual(open_steps(BODY), ["open step", "star step", "numbered step", "nested step"])

    def test_empty(self):
        self.assertEqual(open_steps(None), [])
        self.assertEqual(open_steps("- [x] all done"), [])

    def test_unclosed_fence_hides_the_rest(self):
        self.assertEqual(open_steps("- [ ] a\n```\n- [ ] b"), ["a"])


def out(*lines):
    return json.dumps({"stdout": "\n".join(lines), "stderr": ""})


class Refs(unittest.TestCase):
    def test_pr_create(self):
        self.assertEqual(refs('gh pr create --title "x" --body-file b.md',
                              out("https://github.com/o/r.x/pull/49")), {"pr o/r.x#49"})

    def test_pr_merge(self):
        self.assertEqual(refs("gh pr merge 49 --merge --delete-branch",
                              out("✓ Merged pull request o/r#49 (title)", "✓ Deleted branch feat/48-x")),
                         {"pr o/r#49"})

    def test_issue_close(self):
        self.assertEqual(refs("gh issue close 5 -R o/r", out("✓ Closed issue o/r#5 (Fix o/b#6 crash)")),
                         {"issue o/r#5", "issue o/b#6"})
        self.assertEqual(refs("gh issue close https://github.com/o/r/issues/5",
                              out("! Issue o/r#5 (t) is already closed")), {"issue o/r#5"})

    def test_mixed_commands(self):
        self.assertEqual(refs("gh pr create -f && gh issue close 7",
                              out("https://github.com/o/r/pull/8", "✓ Closed issue o/r#7 (t)")),
                         {"pr o/r#8", "pr o/r#7", "issue o/r#7"})

    def test_other_commands_ignored(self):
        self.assertEqual(refs("gh pr view 8", out("https://github.com/o/r/pull/8")), set())
        self.assertEqual(refs("gh issue create -t x", out("https://github.com/o/r/issues/9")), set())
        self.assertEqual(refs("gh pr merge 8", out("X Pull request o/r#8 is not mergeable")), {"pr o/r#8"})

    def test_failed_command_without_output(self):
        self.assertEqual(refs("gh pr create", out("could not find any commits")), set())


if __name__ == "__main__":
    unittest.main()
