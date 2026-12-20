# CI, workflows, Git and PRs

## CI and workflows
- CI (`.github/workflows/ci.yml`) runs `pytest -q` on every push. Use it as the test source of truth.
- Wait for runs with the Monitor tool: poll status only, 20 to 30 s interval, exit on a terminal state. Do not chain `sleep` commands.
- Workflows (keep them few; similar ones are stacked into one workflow with named jobs):
  - `ci.yml` "Python tests": pytest, once per change (push to main, or the PR), stale runs cancelled.
  - `test-strategies.yml` "Test strategies": `Prepare_data` downloads and normalizes the recorded days from Drive once and shares them as an artifact; one job per strategy (`Fair_value`, `Dip_bump`, ... each with its NO twin) replays both days offline with `stream_day --local`; `Mixed` runs the walk-forward mixed strategy. Add a strategy by adding one line to the matrix.
  - `analyze-trades.yml` "Analyze trades": on demand dumps (`Fair_value_trades`, `Lockin_examples`).
  - `live-paper.yml` "Live paper trading": `Live` (schedule, 6 h jobs, commits to `live_run/`) and `Smoke` (12 minutes on the real feeds when `tyche/live/**` changes).
  - `pmdata-history.yml`: manual PMData download.
- Every workflow has a `concurrency` group with `cancel-in-progress: true` (except the scheduled live job), so a new push cancels the older run. Without it, many pushes pile up runs and exhaust the 20 concurrent jobs of the free plan, which queues everything.
- Reading logs: `python -m tyche.tools.ci_logs ...`. For raw logs use `gh api --allow-escape-sequences repos/<repo>/actions/jobs/<id>/logs`. Logs of a run still in progress may be unavailable.
- Do not use Actions artifacts for results: print to the job summary or commit to the repo. (The private repo hit the artifact quota earlier; the repo is public now.)
- Scheduled workflows can be disabled after 60 days without repo activity. Pushes made with `GITHUB_TOKEN` do not trigger other workflows.

## Git and PR rules
- Work on a branch, never directly on `main`. Stacked PRs: base each on its parent branch. Merge bottom-up, or merge a combined branch and close the stack.
- Commit messages end with the attribution line given by the session. PR descriptions are short and end with the generated-with line.
- Before starting a feature or fix, check for related work (`gh pr list --state open`, `git log --all --grep`).
- Resolve registry conflicts (`STRATEGIES`, `NATIVE_SIDE`, imports in `run_day.py`) by taking the union, then run the arm-equivalence test.
- If a push fails oddly, re-run it once (an SSH hiccup happened) and verify with `git status -sb` and `gh pr list`.
