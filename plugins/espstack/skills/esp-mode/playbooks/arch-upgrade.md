# Arch upgrade

Brings a project with `.espstack/architecture/` up to the installed plugin, in one run and one PR. The tools are in `<plugin>/tools/`.

1. Install the tools' packages with `pip install -r <plugin>/requirements.txt`. Then run every CI check, the same commands as the reusable workflow:
   - `python <plugin>/tools/validate_brief.py --project .`
   - `python <plugin>/tools/validate_manifest.py .espstack/architecture/manifest`
   - `python <plugin>/tools/check_records.py --project .`
   - `python <plugin>/tools/generate_diagrams.py --project . --check`
   - `python <plugin>/tools/hub_links.py check --project .`
   - `python <plugin>/tools/check_architecture.py --project .`
2. Fix each failure by the rule it names. A manifest or brief change goes through playbook `arch-change`. Code inside one component goes through pstack. If the diagrams are stale, generate them again.
3. Review pass. Take the rules in `<plugin>/rules/rules.yaml` that have `review` in `checked_by` and an area of `dependencies`, `structure`, `concurrency`, `hardware` or `interfaces`. Review each one against the manifest and the code. Fix a violation like a check failure. A rule that does not fit is reported in the PR, not changed. The diagram areas are left out, because they judge only the hand drafts of `arch-init`.
4. Compare `.github/workflows/espstack.yml` with `<plugin>/templates/espstack.yml`, and fix the project's copy. The project keeps its own branch names in `push.branches`.
5. Build and run the host tests with `build-flash`. No flash is needed.
6. Write the `version` of `<plugin>/.claude-plugin/plugin.json` to `.espstack/plugin-version`, as one line.
7. Commit, one commit per fixed area at most. Run pstack's `no-comments` on the branch diff and commit its result. Open one PR to the project's `development`, by the project's own PR rules in its `CLAUDE.md`. The developer checks it on the board.

The upgrade is done when all of these hold:

- Every check exits 0.
- The build and the host tests pass.
- The stamp equals the plugin version.

There is no diff of the old and the new rules. The plugin has no tags, so the old `rules.yaml` cannot be read reliably. The review pass covers every area rule on each upgrade.
