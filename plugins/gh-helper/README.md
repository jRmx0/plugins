# gh-helper

Plan work in GitHub issues, and fill every field of a project board.

| Part | What it does |
|---|---|
| `planning-work-in-github-issues` skill | Write the plan as an issue before a branch, and keep the issue current. |
| `filling-project-board-fields` skill | Put each new issue on the repo's board and fill all its custom fields. |
| `hooks/project_fields_check.py` | Remember the issues that a session creates. At stop, block once for each issue with an empty board field or no issue type. |

The hook needs `python` and `gh` on the PATH, and a `gh` token with the `project` scope.
