# plugins — notes for agents

One repo for all of jRmx0's Claude Code plugins. Each plugin lives in `plugins/<name>/` and is listed in `.claude-plugin/marketplace.json`.

## Where things live

- Work is issues in this repo, with a label per plugin (`espstack`, `mermaid-helper`, `gh-helper`).
- Knowledge about one plugin (how it works, decisions, how-tos) goes in `plugins/<name>/wiki/`, changed only by PR. Not the GitHub wiki.
- Branches: `feat/<issue#>-slug` → PR → `development` (default). Every PR closes at least one open issue.
- Reusable ESP-IDF hardware facts go to the hub `jRmx0/esp-knowledge`, not here.

## Rules

- This repo is public. Never commit text, quotes, figures or citations from books or other copyrighted sources.
- Bump only the patch version (`0.0.x`) of a plugin you change.
- No releases and no tags. Users and project CI follow `development`.
- Before a PR, run the tests of each plugin you changed, then `claude plugin validate --strict plugins/<name>` for each and `claude plugin validate --strict .claude-plugin/marketplace.json`. If all of them pass, merge the PR yourself.
- No evals. Review of the rules replaces them.

## espstack

- Scope: architecture only (layers, components, dependencies, interfaces, tasks, decisions, diagrams), ESP-IDF framework only (PlatformIO `framework = espidf` or `idf.py`). Not coding style, power or timing.
- The pilot project is rmx-lt/rmx-mower-gateway ([rmx-lt/rmx-mower-gateway#120](https://github.com/rmx-lt/rmx-mower-gateway/issues/120)): prove each feature on it.
- Rules are in our own words, each with an ID and a rationale. Public sources (Espressif docs URLs) may be cited.
- Projects call the reusable CI workflow `.github/workflows/espstack.yml`. It runs the tools from `plugins/espstack/tools` on `development`.
- Tests: in `plugins/espstack/`, run `pip install -r requirements.txt`, then `python -m unittest discover -s tests`.
