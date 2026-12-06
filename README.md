<h1 align="center">/improve</h1>

<p align="center"><strong>Give Claude Code or Codex a repo, a deadline, and a job to do.</strong><br>
Choose what needs attention. Follow the work on a local board and review each commit alongside the checks that earned it.</p>

<p align="center">
  <a href="#installation">Install</a> · <a href="#first-run">First run</a> · <a href="#the-board">Screenshots</a> · <a href="#troubleshooting">Troubleshooting</a> · <a href="#documentation">Docs</a>
</p>

<p align="center">
  <a href="https://github.com/kshaham/improve-skill/actions/workflows/tests.yml"><img alt="Test workflow status" src="https://github.com/kshaham/improve-skill/actions/workflows/tests.yml/badge.svg"></a>
  <img alt="Python 3.9 or later" src="https://img.shields.io/badge/Python-3.9%2B-3776AB">
  <a href="LICENSE"><img alt="MIT license" src="https://img.shields.io/badge/license-MIT-blue"></a>
</p>

<p align="center">
  <a href="docs/screenshots/README.md"><img src="docs/screenshots/board-tour.gif" width="900" alt="Three board views showing the task queue, focus controls, and completed work"></a><br>
  <sub>From the project’s own ledger. Task positions and the deadline were staged for the screenshots.
  <a href="#the-board">View the stills below.</a></sub>
</p>

<a id="what-you-get"></a>

## Features

- **Set the priorities.** Tell the assistant which bugs, screens, or slow paths matter and what to leave alone. Your answers guide the next round of discovery when the queue runs out.
- **Review the evidence.** A task records the failure, the change, the tests, and the commit. The assistant checks that undoing the fix makes the test fail and tries a case that could disprove it.
- **Steer a run from your browser.** Move a task up the queue, approve a proposal, pause the run, or open the history to see why an idea was rejected.
- **Pick up after an interruption.** A background supervisor can restart a crashed cycle against the saved deadline. The board shows when it is working, waiting for an account limit, or blocked.
- **Carry knowledge into the next run.** The project keeps a searchable history of decisions, dependencies, and tests that reach changed code. The assistant can query just the records it needs. [Knowledge graph guide](references/knowledge-graph.md)

<a id="get-started-in-five-minutes"></a>

## Installation

You need Git and Python 3.9 or later on macOS or Linux. For unattended runs, install and authenticate the CLI for the assistant you plan to use. The local board runs on the Python standard library.

Clone once and link the skill into each assistant you use:

```sh
improve_checkout="$HOME/Code/improve-skill"
git clone https://github.com/kshaham/improve-skill.git "$improve_checkout"

for improve_skills_dir in "$HOME/.claude/skills" "$HOME/.agents/skills"; do
  mkdir -p "$improve_skills_dir"
  if [ -e "$improve_skills_dir/improve" ] || [ -L "$improve_skills_dir/improve" ]; then
    printf 'Keeping existing installation: %s\n' "$improve_skills_dir/improve"
  else
    ln -s "$improve_checkout" "$improve_skills_dir/improve"
  fi
done
```

Existing `~/.codex/skills` installations work too (tested with Codex CLI 0.160.0). Keep one
installation per host so the skill does not appear twice. To update later:

```sh
git -C "$HOME/Code/improve-skill" pull --ff-only
```

## First run

Open the repository you want to improve with a clean working tree. Enter the command in your assistant:

| Assistant | Example | Scope |
| --- | --- | --- |
| Claude Code | `/improve 4h` | Four hours in the current repo |
| Codex | `$improve 90m ~/Code/api` | Ninety minutes in the specified repo |

Answer the ten intake questions in one message if you like. Name a priority, describe a result you can check, and call out anything the assistant should leave alone. The clock starts after intake.

Open the local URL the assistant prints, usually `http://127.0.0.1:8765`. Select a task to inspect its evidence or change its priority. At the end, use the branch and review commands in the final report. Run state stays in the target repo’s `.improve/` directory, which should be excluded from version control.

## The board

**Follow a task.** Open a card for its acceptance checks, files, and verification. Blocked cards record the reason and offer a retry once the blocker clears.

![Board with tasks grouped by status](docs/screenshots/board.png)

**Change the focus.** Choose which categories the next round of discovery should cover and how much parallel work to allow.

![Focus controls with improvement categories and a parallel-agent slider](docs/screenshots/focus.png)

**Review the result.** History keeps completed and rejected tasks with their evidence. Use the commit reference to inspect a change in Git.

![Completed task history with dates and commit references](docs/screenshots/history.png)

The [screenshot gallery](docs/screenshots/README.md) also includes the run overview and knowledge wiki. The [board guide](docs/board.md) covers run health, notifications, phone access, and voice controls.

## How a run works

1. The assistant turns your intake into a focus plan, checks the baseline, and creates an `improve/<date>` branch.
2. It finds a reproducible problem, works on one fix, and runs the repository’s checks. If the fix fails verification, it reverts the attempt and records why.
3. It keeps looking for work until the deadline and writes an hourly report. By default, commits stay on the local branch for your review. [Workflow and boundaries](docs/workflow.md)

## Long unattended runs

For runs that should outlive your terminal, finish the intake in the assistant, then hand
the saved answers to the daemon. It launches one fresh assistant cycle after another until
the saved deadline and starts the board for you.

```sh
improve_daemon="$HOME/Code/improve-skill/scripts/improve-daemon.sh"
improve_repo="$HOME/Code/api"

# A 48-hour Claude Code run, detached, with a watchdog that relaunches after a crash.
mkdir -p "$improve_repo/.improve"
nohup "$improve_daemon" --engine claude --repo "$improve_repo" --for 48h \
  --intake /path/to/intake.json --supervise \
  >"$improve_repo/.improve/launcher.log" 2>&1 </dev/null &

# From another terminal.
"$improve_daemon" --repo "$improve_repo" --status --json
"$improve_daemon" --repo "$improve_repo" --stop
```

For Codex, use `--engine codex`. The [runner guide](docs/running.md) covers resume, recovery, and what happens at the deadline.

## Troubleshooting

| What you see | What to check |
| --- | --- |
| The skill is missing or appears twice | Check the symlink in the host’s skills directory. Keep one installation per assistant and reload the host. |
| The board URL won’t open | Use the URL printed at startup. Check `.improve/board.log` and the board helper’s `--status`. If the port is busy, restart the board with `--port 0`. |
| The board is open but work seems to have stopped | Check the daemon’s `--status --json`. For an account limit, look at `retry_at`. For a parked run, check `last_error` and the journal. |
| The daemon reports a crash | Relaunch the same command to resume the saved run. Use `--supervise` for automatic recovery. |

[Full troubleshooting guide](docs/running.md#troubleshooting)

## Improve-max

For multi-day work such as replacing a subsystem or changing a data format, `improve-max` is a separate premium package. It installs alongside this skill and shares its intake, board, and background runner.

## Documentation

| Guide | Read it for |
| --- | --- |
| [Workflow](docs/workflow.md) | Intake, focus, discovery lanes, evidence, and boundaries |
| [Local board](docs/board.md) | Every view, request type, health signal, phone and voice use, service lifecycle |
| [Runner and recovery](docs/running.md) | Background execution, all CLI options and environment variables, resilience, troubleshooting |
| [Development](docs/development.md) | Fast and slow test suites, browser checks, lint, CI on Linux and macOS with Python 3.9 and 3.13 |
| [Skill instructions](SKILL.md) | The full agent execution contract |
| [Request protocol](references/board.md#board-controls-and-user-requests) | How the skill applies and acknowledges board requests |
| [State schema](references/ledger.md) | Durable run, task, and discovery records |
| [Knowledge graph](references/knowledge-graph.md) | Graph contents, queries, the code layer (impact, test selection, code search), dreaming, history, and restore |

## Development

```sh
python3 -B -m unittest discover -s tests -v                      # fast suite
IMPROVE_TEST_SLOW=1 python3 -B -m unittest discover -s tests -v  # plus soak, scale, performance
python3 tests/lint.py                                            # Python 3.9 grammar, unused imports and locals
uv run --with playwright python tests/browser_board.py           # board checks in a real browser
```

Tests never read your own `IMPROVE_*` settings or write to your real learning store.

Tests use temporary repositories and fake assistant CLIs; nothing launches a paid model run.
See the [development guide](docs/development.md).

Licensed under [MIT](LICENSE).
