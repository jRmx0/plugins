"""Claude Code hook: no issue closes with an unticked plan step (`- [ ]`).

  record  (PostToolUse) remembers the PRs of `gh pr create|merge` and the issues of
          `gh issue close`, read from the command output.
  check   (Stop)        reads each issue (for a PR: the issues it closes); if a body still
          has `- [ ]` outside fenced code, it blocks the stop once and lists the open steps.

  python plan_steps_check.py <issue-or-pr-url>
      One line per open step. Exit 0: none. 1: open steps. 2: GitHub could not be read.

State: ~/.claude/hooks/state/plan-steps-<session>.json  {"pr|issue owner/repo#n": times_reported}
"""
import json
import pathlib
import re
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from issue_fields import GitHubError, graphql  # noqa: E402
from project_fields_check import MAX_REPORTS, load, save, state_path  # noqa: E402

COMMAND = re.compile(r"\bgh\s+(?:(pr)\s+(?:create|merge)|(issue)\s+close)\b")
# gh prints a URL for `pr create` and "owner/repo#n" for `pr merge` and `issue close`.
REF = re.compile(r"(?:https://github\.com/|(?<![\w./-]))([\w.-]+/[\w.-]+)(?:/(?:pull|issues)/|#)(\d+)\b")
UNTICKED = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+\[ \](?:\s+(.*))?$")
FENCE = re.compile(r"^\s*(`{3,}|~{3,})")

QUERY = {
    "issue": "query($o:String!,$r:String!,$n:Int!){repository(owner:$o,name:$r){issue(number:$n){url body}}}",
    "pr": "query($o:String!,$r:String!,$n:Int!){repository(owner:$o,name:$r){"
          "pullRequest(number:$n){closingIssuesReferences(first:50){nodes{url body}}}}}",
}


def open_steps(body):
    """Text of each `- [ ]` line outside fenced code blocks."""
    steps, fence = [], None
    for line in (body or "").splitlines():
        m = FENCE.match(line)
        if m:
            mark = m.group(1)
            if fence is None:
                fence = mark
            elif mark[0] == fence[0] and len(mark) >= len(fence):
                fence = None
            continue
        if fence is None:
            m = UNTICKED.match(line)
            if m:
                steps.append((m.group(1) or "").strip())
    return steps


def refs(command, output):
    """Keys like "pr owner/repo#5" for the gh commands in `command`, found in `output`."""
    kinds = {pr or issue for pr, issue in COMMAND.findall(command)}
    if not kinds:
        return set()
    kind = "pr" if kinds == {"pr"} else "issue" if kinds == {"issue"} else None
    found = set()
    for m in REF.finditer(output):
        k = kind or ("pr" if "/pull/" in m.group(0) else None)
        if k is None:  # shortcut: mixed pr and issue commands in one call, "o/r#n" is ambiguous, so both
            found |= {f"pr {m.group(1)}#{m.group(2)}", f"issue {m.group(1)}#{m.group(2)}"}
        else:
            found.add(f"{k} {m.group(1)}#{m.group(2)}")
    return found


def issues(key):
    """[(issue url, body)] for one key: the issue, or the issues the PR closes."""
    kind, ref = key.split(" ", 1)
    repo, num = ref.split("#")
    owner, name = repo.split("/")
    try:
        r = graphql(QUERY[kind], o=owner, r=name, n=int(num))["repository"]
    except GitHubError as e:
        if "Could not resolve" in str(e):  # wrong kind or gone: issue for a PR number, or vice versa
            return []
        raise
    if not r:
        return []
    if kind == "issue":
        return [(r["issue"]["url"], r["issue"]["body"])] if r.get("issue") else []
    pr = r.get("pullRequest")
    return [(n["url"], n["body"]) for n in pr["closingIssuesReferences"]["nodes"]] if pr else []


def report_lines(key):
    lines = []
    for url, body in issues(key):
        steps = open_steps(body)
        if steps:
            lines.append(f"- {url}:\n" + "\n".join(f"  - [ ] {s}" for s in steps))
    return lines


def record(event):
    tin = event.get("tool_input") or {}
    if event.get("tool_name") not in ("Bash", "PowerShell"):
        return
    found = refs(tin.get("command", ""), json.dumps(event.get("tool_response")))
    if not found:
        return
    path = state_path(event.get("session_id"), "plan-steps")
    data = load(path)
    for k in found:
        data.setdefault(k, 0)
    save(path, data)


def check(event):
    path = state_path(event.get("session_id"), "plan-steps")
    data = load(path)
    if not data:
        return
    blocking = not event.get("stop_hook_active")
    report = []
    for key in list(data):
        try:
            lines = report_lines(key)
        except (GitHubError, OSError, subprocess.SubprocessError):
            continue  # gh missing or offline: keep it, try next stop
        if not lines or data[key] >= MAX_REPORTS:
            del data[key]
        elif blocking:
            data[key] += 1
            report += lines
    save(path, data)
    if report:
        print(json.dumps({
            "decision": "block",
            "reason": "These issues are closed or will close with unticked plan steps. Edit each "
                      "issue body: tick every step that is done, and write a dropped step as "
                      "`- [x] ~~step~~ (dropped: reason)` (planning-work-in-github-issues skill):\n"
                      + "\n".join(report),
        }))


def main(url):
    found = refs("gh issue close" if "/issues/" in url else "gh pr merge", url)
    if not found:
        print("usage: python plan_steps_check.py https://github.com/<owner>/<repo>/(issues|pull)/<n>",
              file=sys.stderr)
        return 2
    try:
        lines = report_lines(found.pop())
    except (GitHubError, OSError, subprocess.SubprocessError) as e:
        print(f"could not read GitHub: {e}", file=sys.stderr)
        return 2
    print("\n".join(lines) or "no open steps")
    return 1 if lines else 0


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] not in ("record", "check"):
        sys.exit(main(sys.argv[1]))
    try:
        ev = json.load(sys.stdin)
        {"record": record, "check": check}[sys.argv[1]](ev)
    except Exception as e:  # a broken hook must never break the session
        print(f"plan_steps_check: {e}", file=sys.stderr)
    sys.exit(0)
