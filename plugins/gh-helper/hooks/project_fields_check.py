"""Claude Code hook: every GitHub issue the agent creates has nothing left empty that
issue_fields.py reports (issue type, pinned issue fields, board fields).

  record  (PostToolUse) remembers issue URLs created by `gh issue create|transfer`.
  check   (Stop)        runs issue_fields.gaps() on each remembered issue; if something
          is empty, it blocks the stop once and tells the agent what is missing.

State: ~/.claude/hooks/state/project-fields-<session>.json  {url: times_reported}
"""
import json
import pathlib
import re
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from issue_fields import ISSUE_URL, GitHubError, gaps  # noqa: E402

STATE_DIR = pathlib.Path.home() / ".claude" / "hooks" / "state"
CREATE_CMD = re.compile(r"\bgh\s+issue\s+(create|transfer)\b")
MAX_REPORTS = 2  # stop nagging about an issue after this many blocked stops


def state_path(session, name="project-fields"):
    return STATE_DIR / f"{name}-{re.sub(r'[^\w-]', '_', session or 'default')}.json"


def load(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def save(path, data):
    if data:
        STATE_DIR.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data), encoding="utf-8")
    else:
        path.unlink(missing_ok=True)


def record(event):
    tool = event.get("tool_name", "")
    tin = event.get("tool_input") or {}
    if tool not in ("Bash", "PowerShell") or not CREATE_CMD.search(tin.get("command", "")):
        return
    urls = {"https://github.com/%s/%s/issues/%s" % m
            for m in ISSUE_URL.findall(json.dumps(event.get("tool_response")))}
    if not urls:
        return
    path = state_path(event.get("session_id"))
    data = load(path)
    for u in urls:
        data.setdefault(u, 0)
    save(path, data)


def check(event):
    path = state_path(event.get("session_id"))
    data = load(path)
    if not data:
        return
    blocking = not event.get("stop_hook_active")
    report = []
    for url in list(data):
        try:
            found = gaps(url)
        except (GitHubError, OSError, subprocess.SubprocessError):
            continue  # gh missing, offline or no scope: keep it, try next stop
        if not found:
            del data[url]
        elif data[url] >= MAX_REPORTS:
            del data[url]
        elif blocking:
            data[url] += 1
            report.append(f"- {url}: " + "; ".join(found))
    save(path, data)
    if report:
        print(json.dumps({
            "decision": "block",
            "reason": "Issues created this session have empty fields. Fill them with the "
                      "filling-issue-fields skill; choose every value from each "
                      "issue's context (ask the user if one can't be decided):\n" + "\n".join(report),
        }))


if __name__ == "__main__":
    try:
        ev = json.load(sys.stdin)
        {"record": record, "check": check}[sys.argv[1]](ev)
    except Exception as e:  # a broken hook must never break the session
        print(f"project_fields_check: {e}", file=sys.stderr)
    sys.exit(0)
