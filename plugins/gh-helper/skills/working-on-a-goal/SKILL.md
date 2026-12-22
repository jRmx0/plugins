---
name: working-on-a-goal
description: Use when the user names a goal to implement ("do the goal ...", "make X work" where X is the title of a goal issue), names or links a phase issue ("do phase X"), names several goals to do in one run, or asks to write, plan or change a goal or a phase.
---

# Working on Goals and Phases

## Overview

A goal says what the project achieves next, in words that a user of the product understands. It can need any number of epics and issues, in one repo or in many. The goal and its work are linked in one place only: the **Goal** field of the project board.

A phase groups goals that follow each other and that one agent run can do. It is one issue, and its goals are its sub-issues. The user points at the phase, and that is enough to start.

| Part | Where it is | What it holds |
|---|---|---|
| Phase issue | The project's home repo | What works after the phase, what a person prepares before it and checks after it. Its sub-issues are goals, in build order. |
| Goal issue | The project's home repo | What we achieve, how we check it, decisions. Never a list of issues. |
| Goal field option | The project board | The exact title of the goal issue, with a one-sentence description |
| Epics and issues | The repo whose code they change | The work. Each one has the Goal field set. |

The **home repo** is the repo that `CLAUDE.md` names for goals. If it names none and the project has one repo, that repo is the home repo. If it names none and there are several repos, ask the user once and write the answer in `CLAUDE.md`. `CLAUDE.md` also names the board.

If there is no board, or the board has no Goal field, tell the user what is missing and ask before you create it.

## Do a goal

1. **Find the goal issue** by its title in the home repo. If no title matches clearly, show the closest ones and ask. Read the whole issue.
2. **Collect the work** from the board:
   ```bash
   gh project item-list <N> --owner <owner> --limit 500 --query 'goal:"<title>" is:issue is:open' --format json --jq '.items[].content | select(.url) | .url'
   ```
   The result includes the goal issue itself. The order is the board order.
3. **Read what blocks each issue:** `gh issue view <url> --json title,body,blockedBy`. Do a blocker first. If an open blocker belongs to another goal, do not start the blocked issue. Report it.
4. **Make sure that the plan is complete.** Compare the issues with the goal's "Done when". If work is missing, write the missing issues first (`planning-work-in-github-issues`).
5. **Do the issues one at a time**, blockers first, then board order. An epic is done through its sub-issues. Follow the rules of the repo that the issue is in, also for merge and deploy.
6. **If an issue fails** and you cannot fix it, write the cause and what you tried in a comment on that issue. Skip everything that it blocks. Continue with the rest.
7. **Collect the work again** (step 2) until only the goal issue is left, or only issues that you cannot do.
8. **Run each check in "Done when".** Tick a check only after you saw it pass. Leave a check that needs a person open, and write in a comment exactly what the person does and what they must see.
9. **Close the goal** only when every check is ticked.
10. **Report:** what works now, what does not, and what the user must check.

**Several goals in one run, without a phase:** do them in the order of the options in the Goal field, one goal at a time.

## Do a phase

1. **Find the phase issue** by its link or title in the home repo. Read the whole issue.
2. **Read "Before the start".** If a step is open, tell the user which one and stop. Do not start a phase that waits for a person.
3. **List its goals in order:** `gh issue view <url> --json subIssues`. Skip the closed ones, so that a second run continues where the first one stopped.
4. **Do each goal** with the steps of "Do a goal". If a goal has only checks for a person left, continue with the next goal, unless the next goal says that it needs that check first.
5. **Run the checks in "Done when" of the phase.** Close the phase only when every goal is closed and every check is ticked.
6. **Report once at the end:** the result of each goal, then one list of everything that the user must check.

## Write a goal

1. Write the goal issue in the home repo with the template below. Give it the issue type for goals, if the project has one.
2. Add an option with the same title to the Goal field, at its place in the build order. The first option is built first.
3. Set the Goal field of the goal issue to its own option.
4. Plan the work as epics and issues in the repos where the code is (`planning-work-in-github-issues`). Set the Goal field on each one. Set "blocked by" between issues that need an order, also across repos.

```markdown
## What we achieve
<two or three sentences, from the user's view>

## What works at the end
- <something that a person can do or see>

## Not in this goal
- <what a reader could expect, but is not included>

## Before the start
- [ ] <what a person must prepare: hardware, access, a decision>

## Done when
- [ ] <a check with a clear result. Write "(person)" if an agent cannot do it.>

## Decisions
- <a decision and its reason>
```

The title of a goal says the result, not the method and not the component: "Make the mower follow a path", not "Path controller in the firmware". It has no number, because the order changes.

## Write a phase

1. Group goals that follow each other in the build order. End the phase where a person must check or decide something before the work can continue. A goal that stands alone needs no phase: the user points at the goal.
2. Write the phase issue in the home repo with the parts "What works after this phase", "Before the start" and "Done when". Give it the issue type for phases, if the project has one. If the board requires a Goal value, use the option for no goal.
3. Add its goals as sub-issues in build order: `gh issue edit <phase> --add-sub-issue <goal>,<goal>`. A goal has one phase at most.
4. Collect in "Before the start" everything that a person must prepare for any goal of the phase, so that the run does not stop in the middle.

## Common Mistakes

| Mistake | Fix |
|---|---|
| Issues listed or linked in the goal issue | Delete the list. The board shows it and is always current. |
| Epics as sub-issues of the goal issue | Set the Goal field. Epics stay independent in their own repos. Only goals are sub-issues, and only of a phase. |
| Goals of a phase written as a list in its body | Use sub-issues. GitHub shows their order and progress. |
| Goal title changed, option not | Change both at the same time, or the search finds nothing |
| Option edited through the API without the ids of the existing options | GitHub makes new options and every item loses its value. Send all options with their ids. |
| Goal closed because all issues are closed | Closed issues are not the result. Run the checks in "Done when". |
