"""Claude Code hook: every GitHub issue the agent creates has all project board fields
filled, and an issue type when its owner org defines issue types.

  record  (PostToolUse) remembers issue URLs created by `gh issue create|transfer`
          or the GitHub MCP issue_write tool (method create).
  check   (Stop)        looks up each remembered issue; if it sits on a project with an
          empty custom field, or is off the boards its repo is linked to, it blocks the
          stop once and tells the agent what is missing. Generic: field names and
          options come from the board, never from this file.

State: ~/.claude/hooks/state/project-fields-<session>.json  {url: times_reported}
"""
import json
import pathlib
import re
import subprocess
import sys

STATE_DIR = pathlib.Path.home() / ".claude" / "hooks" / "state"
ISSUE_URL = re.compile(r"https://github\.com/([\w.-]+)/([\w.-]+)/issues/(\d+)")
CREATE_CMD = re.compile(r"\bgh\s+issue\s+(create|transfer)\b")
CUSTOM_TYPES = {"SINGLE_SELECT", "TEXT", "NUMBER", "DATE", "ITERATION"}
MAX_REPORTS = 2  # stop nagging about an issue after this many blocked stops

QUERY = """
query($o:String!,$r:String!,$n:Int!){repository(owner:$o,name:$r){
  owner{... on Organization{issueTypes(first:1){totalCount}}}
  projectsV2(first:20){nodes{title url closed}}
  issue(number:$n){issueType{name} projectItems(first:20){nodes{
    project{title url fields(first:50){nodes{... on ProjectV2FieldCommon{name dataType}}}}
    fieldValues(first:50){nodes{
      ... on ProjectV2ItemFieldSingleSelectValue{field{... on ProjectV2FieldCommon{name}}}
      ... on ProjectV2ItemFieldTextValue{field{... on ProjectV2FieldCommon{name}}}
      ... on ProjectV2ItemFieldNumberValue{field{... on ProjectV2FieldCommon{name}}}
      ... on ProjectV2ItemFieldDateValue{field{... on ProjectV2FieldCommon{name}}}
      ... on ProjectV2ItemFieldIterationValue{field{... on ProjectV2FieldCommon{name}}}
    }}}}}}}
"""


def state_path(session):
    return STATE_DIR / f"project-fields-{re.sub(r'[^\w-]', '_', session or 'default')}.json"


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
    if tool in ("Bash", "PowerShell"):
        if not CREATE_CMD.search(tin.get("command", "")):
            return
    elif tool.endswith("__issue_write"):
        if tin.get("method") != "create":
            return
    else:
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


def problems(url):
    """List of problem strings for one issue; [] when complete. None when the lookup failed."""
    owner, repo, num = ISSUE_URL.match(url).groups()
    res = subprocess.run(
        ["gh", "api", "graphql", "-f", f"query={QUERY}",
         "-F", f"o={owner}", "-F", f"r={repo}", "-F", f"n={num}"],
        capture_output=True, text=True, encoding="utf-8", timeout=30)
    try:
        repo_data = json.loads(res.stdout)["data"]["repository"]
    except (ValueError, KeyError, TypeError):
        return None
    if not repo_data or not repo_data.get("issue"):
        return []  # deleted or transferred away: nothing to check
    items = repo_data["issue"]["projectItems"]["nodes"]
    out = []
    org_types = ((repo_data.get("owner") or {}).get("issueTypes") or {}).get("totalCount", 0)
    if org_types and not repo_data["issue"].get("issueType"):
        out.append(f"no issue type; set one of {owner}'s issue types "
                   f"(gh api orgs/{owner}/issue-types, then gh issue edit <url> --type <name>)")
    on_board = {i["project"]["url"] for i in items}
    for p in repo_data["projectsV2"]["nodes"]:
        if not p["closed"] and p["url"] not in on_board:
            out.append(f'not on board "{p["title"]}" ({p["url"]}), which this repo is linked to')
    for i in items:
        fields = {f["name"] for f in i["project"]["fields"]["nodes"]
                  if f and f.get("dataType") in CUSTOM_TYPES}
        filled = {v["field"]["name"] for v in i["fieldValues"]["nodes"] if v and v.get("field")}
        empty = sorted(fields - filled)
        if empty:
            out.append(f'board "{i["project"]["title"]}": empty {", ".join(empty)}')
    return out


def check(event):
    path = state_path(event.get("session_id"))
    data = load(path)
    if not data:
        return
    blocking = not event.get("stop_hook_active")
    report = []
    for url in list(data):
        try:
            found = problems(url)
        except (OSError, subprocess.SubprocessError):
            found = None
        if found is None:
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
            "reason": "Issues created this session have gaps. Fill board fields with the "
                      "filling-project-board-fields skill; choose every value from each "
                      "issue's context (ask the user if one can't be decided):\n" + "\n".join(report),
        }))


if __name__ == "__main__":
    try:
        ev = json.load(sys.stdin)
        {"record": record, "check": check}[sys.argv[1]](ev)
    except Exception as e:  # a broken hook must never break the session
        print(f"project_fields_check: {e}", file=sys.stderr)
    sys.exit(0)
