---
name: planning-work-in-github-issues
description: Use when starting a non-trivial code change in a repository with a GitHub remote, before creating a branch, commit or PR; when the plan for in-progress work changes, scope grows, or work is split, deferred or abandoned; and when about to write a TODO list, plan, open question or knowledge note into a repo markdown file.
---

# Planning Work in GitHub Issues

## Overview

GitHub Issues is the planning ground: every non-trivial change is written down as an issue **before** code, and the issue tracks the truth while work happens. Plans live on GitHub, not in local plan files. No approval wait: create the issue and proceed.

**Where things go:** tasks, open questions, "not yet done" → issues (on the project board if the repo uses one). Facts, how-tos, decisions → the wiki if the project uses one (its `CLAUDE.md` says which): if it says pages live in `wiki/` folders, edit them there through PRs (never the GitHub wiki directly), otherwise edit the GitHub wiki; with no wiki, the README. Repo markdown is a short README, `CLAUDE.md` and, where used, `wiki/`.

## When to Use

- Any change that will get its own PR (feature, bugfix, refactor, docs set).
- Plan changed mid-work → update the issue first, then continue.
- **Skip** for typos, formatting, one-line config tweaks. Commit them directly or bundle into a related PR.

## Workflow

1. **Search first:** `gh issue list --search "<keywords>" --state all`. Reuse an existing issue instead of duplicating.
2. **Create the issue** (body template below) with its type or labels, and put it on the project board if there is one (see Project Board).
3. **Split if needed:** work with 2+ independently shippable parts → parent issue + one sub-issue per PR-sized part. Mark ordering with blocked-by.
   **Goals:** if the work belongs to a goal, set the board's Goal field on the parent and on every sub-issue. Never list work issues in the goal issue. To do or write a goal or a phase, use the working-on-a-goal skill.
4. **Branch** `<issue#>-<short-slug>` (e.g. `42-gps-fix-timeout`), or the repo's branch convention if its `CLAUDE.md` names one. Set the board's status field to its in-progress option.
5. **Implement.** On any plan change, edit the issue body (keep it the current truth) and add a comment saying what changed and why. Tick checklist items as they are done.
6. **PR** body contains `Closes #<issue>` (one keyword per issue): every PR closes at least one **open** issue. `Refs` is only a mention, never the link. Steps after merge (deploy, server changes, live checks) go in their own issue, blocked by the implementation issue and closed by hand; such an issue has no PR. One issue never spans several PRs: split into sub-issues. If the work belongs to a closed issue, reopen it before opening or linking the PR (a PR linked to a closed issue moves it back to In Progress on the board). Parent closes when its last sub-issue closes; close it manually if not.
7. **Tick the plan before it closes.** When you open a PR, tick every plan step of each issue it closes that the PR completes. Write a dropped step as `- [x] ~~step~~ (dropped: reason)`. Do the same before you close an issue by hand. An issue never closes with `- [ ]` left: `Closes #n` closes it at merge, after the last moment anyone looks. A Stop hook lists the steps still open.
8. Deferred/out-of-scope findings → new issue, not a TODO comment.
9. **Knowledge learned** (verified facts, decisions, how-tos) → update the wiki page in the same change: in the repo's `wiki/` folder in the same PR when the project uses them, otherwise the wiki clone (commit and push).

## Issue Body Template

```markdown
## Goal
<why; the problem, one or two sentences>

## Plan
- [ ] <step>
- [ ] <step>

## Done when
- <verifiable acceptance criterion>

## Notes
<constraints, links, decisions; append "Plan change (YYYY-MM-DD): ..." entries here>
```

Title: imperative, specific ("Add RTK fix timeout to GPS driver"), no `[feat]` prefixes (the type does that).

## Types, Fields and Labels

Read what the repo offers from GitHub. Do not assume it from memory or from another repo.

- Type: read the repo's types with `gh api graphql -f query='{repository(owner:"<owner>",name:"<repo>"){issueTypes(first:50){nodes{name description isEnabled}}}}'`. Set one with `--type`. A parent issue gets the type for parents, if the repo has one (often Epic).
- Fields: the type, its pinned issue fields and the board fields come from the filling-issue-fields skill. **REQUIRED SUB-SKILL:** use it after you create each issue and sub-issue. When work starts (step 4) or the plan changes, update the fields that no longer match.
- Labels: read them with `gh label list --json name,description`. Apply every label whose description fits the issue. Never create a label without the user's OK.

Status is **not** a label. It is the board's Status field, plus open/closed and the linked PR.

## Quick Reference (verified on gh 2.102)

```bash
gh issue create --title "..." --body-file plan.md --type <Type> --label <label>
gh issue create --title "..." --body-file sub.md --type <Type> --parent 41   # sub-issue
gh issue edit 41 --add-sub-issue 43,44          # attach existing issues
gh issue edit 44 --add-blocked-by 43            # ordering dependency
gh issue edit 42 --body-file plan.md            # rewrite plan (keep current)
gh issue comment 42 --body "Plan change: ..."   # record why
gh issue view 41                                 # shows sub-issue progress
```

Write bodies to a temp file and use `--body-file`; multi-line `--body` breaks across shells. Older `gh` without `--parent`: `gh extension install yahsan2/gh-sub-issue`.

## Common Mistakes

| Mistake | Fix |
|---|---|
| Code first, issue written afterwards to match | Issue before branch, always |
| Plan changed, issue left stale | Edit body + comment before continuing |
| One giant issue for a multi-PR effort | Parent (the repo's parent type, often Epic) + sub-issues, one PR each |
| Task list in parent body duplicating sub-issues | Use native sub-issues; GitHub shows progress |
| Issue closed with `- [ ]` steps left | Before the PR or the close, tick each done step; write a dropped one as `- [x] ~~step~~ (dropped: reason)` |
| `Closes #1, #2` | `Closes #1, closes #2`: keyword per issue |
| PR for follow-up work linked to a closed issue | Reopen the issue first, then link it |
| Local `plan.md` committed as the source of truth | Plan lives in the issue |
| "Open items" / "not yet done" section in a README or wiki page | One issue each; the page links the issues |
| Wiki or README edited, but it still describes the old state | Update the page in the same change |
