# Arch improve

An improve run makes the architecture of an existing project better after it grew, in small rounds. The developer asks for a run and can give the number of rounds. The default is 1. A round reads its state from GitHub, not from memory, so a run also works under `/loop`.

## The run

- One tracking issue in the project repo holds the run: the number of rounds, and the done and the rejected ideas. The first round opens it, with a title that starts with `arch-improve:` and the number of rounds in its body, and creates the branch. A later round finds the open issue and checks out its branch.
- The whole run is one branch and one PR. Each round pushes its commit to the branch.
- Each round writes one comment on the tracking issue that starts with `Round <n>:`. The number of these comments is the number of rounds done. Other comments do not count.
- After the last round, or after a round that finds nothing worth changing, the run ends and a loop stops. If the branch has a commit, run pstack's `no-comments` on the branch diff, commit its result, and open the PR to the project's `development`. Its body says `Closes` with the tracking issue and follows the project's own PR rules in its `CLAUDE.md`. The developer checks it on the board. If the branch has no commit, close the tracking issue as not planned, with no PR.

## One round

1. Read the tracking issue: the ideas done and rejected so far. If the branch has a commit that no comment names, the last round stopped before its comment. Write that comment, then end this round.
2. Find candidates. Start with what changed since the architecture was written: compare `features.yaml` and the brief with the manifest. Then read the output of `check_architecture.py --project .` and the code. Then apply the `review` rules of the areas `dependencies`, `structure`, `concurrency`, `hardware` and `interfaces`.
3. Keep a candidate only with evidence: the rule ID it breaks, or a cost in the code now, at `file:line`. Examples of a cost: duplicated logic, a component with two reasons to change, a header that nobody uses, a feature in the wrong layer, a cycle that the code works around. "Cleaner", "more flexible" or "for later" is not evidence. Drop a candidate that the tracking issue, or an earlier `arch-improve:` issue, open or closed, already holds.
4. If no candidate is left, comment `Round <n>: nothing worth changing` on the tracking issue and end the run, also inside a loop. This is a valid result.
5. Take the candidate with the highest cost. Make one change, small enough to review in one sitting. A change to components, headers or layers goes through playbook `arch-change`. Code inside one component goes through pstack.
6. Keep the behavior: every check of `check_architecture.py --project .` and the other CI checks pass, and the build and the host tests pass through `build-flash`.
7. Commit. Then comment on the tracking issue: the evidence, the change, the commit, and each rejected candidate with its reason.

## Out of scope

Coding style, power and timing are not architecture. A round never changes the brief or the requirements. A rule that does not fit still holds: report it in the tracking issue, because a rule change is a plugin change.
