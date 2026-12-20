# gh-helper

Plan work in GitHub issues, and fill every field that an issue needs.

| Part | What it does |
|---|---|
| `planning-work-in-github-issues` skill | Write the plan as an issue before a branch, and keep the issue current. |
| `filling-issue-fields` skill | Fill everything that `issue_fields.py` lists as empty, with values chosen from the issue's context. |
| `hooks/issue_fields.py` | Ask GitHub what one issue still needs: its type, the issue fields that the type pins, and the fields of each board that it is on. Names no field, type or owner. |
| `hooks/project_fields_check.py` | Remember the issues that a session creates. At stop, run `issue_fields.py` on each and block once when something is empty. |

The hook needs `python` and `gh` on the PATH. The `gh` token needs the `project` scope, and `read:user` for issue fields in personal repos.

Tests: in `plugins/gh-helper/`, run `python -m unittest discover -s tests`.
