"""List what a GitHub issue still needs: its issue type, the issue fields that the type
pins (org- or user-level), and the custom fields of every board the issue is on.
Everything is read from GitHub at run time; no field, type or owner is named here.

  python issue_fields.py <issue-url>
      One line per empty slot, with the options to choose from.
      Exit 0: nothing empty. 1: something empty. 2: GitHub could not be read.

The Stop hook (project_fields_check.py) imports gaps() from here, so the hook and the
agent always see the same list.
"""
import json
import re
import subprocess
import sys

ISSUE_URL = re.compile(r"https://github\.com/([\w.-]+)/([\w.-]+)/issues/(\d+)")
BOARD_TYPES = {"SINGLE_SELECT", "TEXT", "NUMBER", "DATE", "ITERATION"}  # custom board fields

ISSUE_QUERY = """
query($o:String!,$r:String!,$n:Int!){repository(owner:$o,name:$r){
  issueTypes(first:50){nodes{name isEnabled}}
  projectsV2(first:20){nodes{id title url closed}}
  issue(number:$n){
    issueType{name pinnedFields{
      ... on IssueFieldCommon{name}
      ... on IssueFieldSingleSelect{options{name}}
      ... on IssueFieldMultiSelect{options{name}}}}
    issueFieldValues(first:50){nodes{
      ... on IssueFieldDateValue{field{... on IssueFieldCommon{name}}}
      ... on IssueFieldMultiSelectValue{field{... on IssueFieldCommon{name}}}
      ... on IssueFieldNumberValue{field{... on IssueFieldCommon{name}}}
      ... on IssueFieldSingleSelectValue{field{... on IssueFieldCommon{name}}}
      ... on IssueFieldTextValue{field{... on IssueFieldCommon{name}}}}}
    projectsV2(first:20){nodes{id title url closed}}}}}
"""

# Read from the board side: issue.projectItems misses items on a board of another owner.
BOARD_QUERY = """
query($id:ID!,$q:String!,$after:String){node(id:$id){... on ProjectV2{
  fields(first:50){nodes{
    ... on ProjectV2FieldCommon{name dataType isIssueField}
    ... on ProjectV2SingleSelectField{options{name}}}}
  items(first:100,after:$after,query:$q){pageInfo{hasNextPage endCursor} nodes{
    content{... on Issue{url}}
    fieldValues(first:50){nodes{
      ... on ProjectV2ItemFieldValueCommon{field{... on ProjectV2FieldCommon{name}}}}}}}}}}
"""


class GitHubError(Exception):
    pass


def graphql(query, **variables):
    args = ["gh", "api", "graphql", "-f", f"query={query}"]
    for k, v in variables.items():
        if v is not None:
            args += ["-F" if isinstance(v, int) else "-f", f"{k}={v}"]
    res = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", timeout=30)
    try:
        out = json.loads(res.stdout)
    except ValueError:
        raise GitHubError(res.stderr.strip() or "gh returned no JSON")
    if out.get("errors"):
        raise GitHubError("; ".join(e.get("message", "") for e in out["errors"]))
    return out["data"]


def options(field):
    names = [o["name"] for o in field.get("options") or []]
    return f" (options: {', '.join(names)})" if names else ""


def find_gaps(repo, boards):
    """Pure part. repo: ISSUE_QUERY's repository; boards: [(board, fields, item or None)]."""
    issue = repo["issue"]
    out = []
    types = [t["name"] for t in repo["issueTypes"]["nodes"] if t["isEnabled"]]
    itype = issue.get("issueType")
    if types and not itype:
        out.append(f"type: empty (options: {', '.join(types)})")
    filled = {(v.get("field") or {}).get("name") for v in issue["issueFieldValues"]["nodes"] if v}
    for f in (itype or {}).get("pinnedFields") or []:
        if f.get("name") and f["name"] not in filled:
            out.append(f'issue field "{f["name"]}": empty{options(f)}')
    on = {b["url"] for b, _, item in boards if item}
    for p in repo["projectsV2"]["nodes"]:
        if not p["closed"] and p["url"] not in on:
            out.append(f'board "{p["title"]}" ({p["url"]}): issue is not on it; the repo is linked to it')
    for board, fields, item in boards:
        if not item:
            continue
        have = {(v.get("field") or {}).get("name") for v in item["fieldValues"]["nodes"] if v}
        for f in fields:
            # An issue-field column is checked as a pinned field, not as a board field.
            if f and f.get("dataType") in BOARD_TYPES and not f.get("isIssueField") and f["name"] not in have:
                out.append(f'board "{board["title"]}" field "{f["name"]}": empty{options(f)}')
    return out


def board_item(board, owner, name, url):
    """(fields, item or None) for one board, paging through this repo's items."""
    after = None
    while True:
        node = graphql(BOARD_QUERY, id=board["id"], q=f"repo:{owner}/{name}", after=after)["node"]
        for it in node["items"]["nodes"]:
            if (it.get("content") or {}).get("url") == url:
                return node["fields"]["nodes"], it
        page = node["items"]["pageInfo"]
        if not page["hasNextPage"]:
            return node["fields"]["nodes"], None
        after = page["endCursor"]


def gaps(url):
    """Empty slots of one issue; [] when complete or when the issue is gone.
    Raises GitHubError when GitHub could not be read (offline, no token, missing scope)."""
    owner, name, num = ISSUE_URL.match(url).groups()
    repo = graphql(ISSUE_QUERY, o=owner, r=name, n=int(num))["repository"]
    if not repo or not repo.get("issue"):
        return []  # deleted or transferred away
    url = f"https://github.com/{owner}/{name}/issues/{num}"
    boards = {}
    for p in repo["projectsV2"]["nodes"] + repo["issue"]["projectsV2"]["nodes"]:
        if not p["closed"]:
            boards[p["id"]] = p
    return find_gaps(repo, [(b, *board_item(b, owner, name, url)) for b in boards.values()])


def main(argv):
    if len(argv) != 2 or not ISSUE_URL.match(argv[1]):
        print("usage: python issue_fields.py https://github.com/<owner>/<repo>/issues/<n>", file=sys.stderr)
        return 2
    try:
        found = gaps(argv[1])
    except (GitHubError, OSError, subprocess.SubprocessError) as e:
        print(f"could not read GitHub: {e}", file=sys.stderr)
        print("A missing token scope shows up here; add it with: gh auth refresh -h github.com -s <scope>",
              file=sys.stderr)
        return 2
    for line in found:
        print(line)
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
