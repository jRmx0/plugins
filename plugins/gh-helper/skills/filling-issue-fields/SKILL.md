---
name: filling-issue-fields
description: Use when you create, transfer or reopen a GitHub issue. Also use when a hook reports an issue with empty fields.
---

# Filling Issue Fields

## Overview

An issue is not finished until nothing is left empty: its issue type, every issue field that its type pins, and every custom field of every board it is on. Which of these exist differs per owner and changes over time, so never take them from memory, docs or this skill. Ask GitHub with the script.

Convention: a field that the issue type pins is required. GitHub itself only shows pinned fields. We require them.

## Steps

1. **List what is empty:**
   ```bash
   python "${CLAUDE_PLUGIN_ROOT}/hooks/issue_fields.py" <issue-url>
   ```
   One line per empty slot, with its options. Exit 0 means nothing is empty: you are done. Exit 2 means that the script cannot read GitHub. Fix the cause that it prints (often a token scope: `gh auth refresh -h github.com -s <scope>`).
2. **Choose each value from the issue's context:** what the work is, what it touches, how urgent and how large it is. Pick only from the listed options. If the context cannot decide a value, ask the user. Never leave it empty and never pick a default to get done.
3. **Set each value** with the matching command below.
4. **Run the script again** until it exits 0. Setting the type can pin new fields, so the list can grow once.

## Setting values

Type:
```bash
gh issue edit <issue-url> --type <Type>
```

Issue field (pinned by the type). Read the field and option ids, then set them:
```bash
gh api graphql -f query='{repository(owner:"<owner>",name:"<repo>"){issue(number:<n>){id issueType{pinnedFields{... on IssueFieldCommon{name} ... on IssueFieldSingleSelect{id options{id name}}}}}}}'
gh api graphql -f query='mutation($i:ID!,$f:ID!,$o:ID!){setIssueFieldValue(input:{issueId:$i,issueFields:[{fieldId:$f,singleSelectOptionId:$o}]}){clientMutationId}}' -f i=<issue-id> -f f=<field-id> -f o=<option-id>
```
Other field kinds use `textValue`, `numberValue`, `dateValue` or `multiSelectOptionIds` instead of `singleSelectOptionId`.

Board ("issue is not on it", or a board field):
```bash
gh project item-add <N> --owner <board-owner> --url <issue-url>
gh project item-edit <N> --owner <board-owner> --url <issue-url> --field "<Field>" --value "<Option>"
```
If `--url` fails (older `gh`, or "is not an item in project" for an issue of another owner): get the item id from `gh project item-list <N> --owner <board-owner> --format json` and use `--id <item-id> --project-id <project-id> --field-id <field-id> --single-select-option-id <option-id>`.

## When the script is wrong

If GitHub shows something empty that the script did not list, or the script lists something that does not exist, fix `issue_fields.py` (and its tests). Do not add a rule to this skill. Written-down facts about GitHub go stale.

## Common Mistakes

| Mistake | Fix |
|---|---|
| Value copied from CLAUDE.md, a skill or an older issue | Choose from the script's options and the issue's context |
| Only the type set, or only Status | Run the script until it exits 0 |
| Assumed board automation fills fields | Automation can add the item and set Status. You fill the rest. |
| Sub-issues left empty because the parent is filled | Each issue is checked on its own |
