---
name: filling-project-board-fields
description: Use when creating, transferring or reopening a GitHub issue (gh issue create, GitHub MCP issue_write) in a repository linked to a GitHub Project board, or when a hook reports an issue with empty project fields.
---

# Filling Project Board Fields

## Overview

An issue on a project board is not finished until **every custom field of that board has a value**. The fields and their options come from the board itself, never from memory or docs: boards change, copies of their values drift.

## Steps

1. **Find the board.** Projects linked to the repo:
   ```bash
   gh api graphql -f query='{repository(owner:"<owner>",name:"<repo>"){projectsV2(first:10){nodes{number title owner{... on Organization{login} ... on User{login}}}}}}'
   ```
   None linked → no board, nothing to do.
2. **Put the issue on it.** Repo automation often adds new issues; adding again is harmless ("already exists"):
   ```bash
   gh project item-add <N> --owner <owner> --url <issue-url>
   ```
3. **Read the board's fields and options now:**
   ```bash
   gh project field-list <N> --owner <owner> --format json
   ```
   Custom fields are the ones you fill (single select, text, number, date, iteration). Built-ins (Title, Assignees, Labels, Repository, Milestone, Linked pull requests, Reviewers, Parent issue, Sub-issues progress, Created, Updated, Closed) are not.
4. **Choose each value from the issue's context:** what the work is, which component it touches, how urgent it is, whether it starts now. Pick from the board's options only; never invent one. If the context truly cannot decide a field, ask the user rather than leaving it empty.
5. **Set each field** (one per call):
   ```bash
   gh project item-edit <N> --owner <owner> --url <issue-url> --field "<Field>" --value "<Option>"
   ```
   Older `gh` without `--url`: get the item id from `gh project item-list` and use `--id <item-id> --project-id <project-id> --field-id <field-id> --single-select-option-id <option-id>`.
6. **Verify:** `gh issue view <issue-url> --json projectItems` or `gh project item-list <N> --owner <owner> --format json`; every custom field shows a value.

Needs the token's `project` scope: `gh auth refresh -s project`.

## Common Mistakes

| Mistake | Fix |
|---|---|
| Field values copied from CLAUDE.md, a skill or an older issue | Read `field-list` every time |
| Only Status set | Every custom field, every time |
| Assumed the add-to-project workflow fills fields | It only adds the item; you fill the fields |
| Default value picked to get it done | Choose from context; ask if undecidable |
| Sub-issues left empty because the parent is filled | Each issue is its own board item |
