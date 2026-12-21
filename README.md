<h1 align="center">
  <img src="./assets/brand/project-done.png" width="560" alt="Project Done — You decide. Agents execute. Knowledge stays.">
</h1>
<p align="center">
  English · <a href="./README.zh-CN.md">简体中文</a> ·
  <a href="#quick-start">Quick start</a> ·
  <a href="./docs/en/guide.md">User guide</a> ·
  <a href="./examples/README.md">Worked examples</a> ·
  <a href="./LICENSE">MIT</a>
</p>

**Project Done takes a feature or bug fix from an agreed plan to code you can review — as three Codex skills or as an agent-agnostic Python package.** You decide what should change, approve the approach and set the limits. Agents implement, test and review the change within those limits.

When you come back, you get a suggested reading order for the diff, the checks that actually ran and the risks that remain. If someone else picks up the work, a short Markdown record can tell them which decisions still stand. If you want to maintain the code yourself, ask for a walkthrough that traces one request through the code, from entry point to result.

> **Repository note.** Alongside the original Codex skills, this repository ships an **agent-agnostic Python port** — the same rulebook as a CLI and an importable API, usable from Claude Code, Cursor, or any agent. See [Using the port outside Codex](#using-the-port-outside-codex) and [STRUCTURE.md](STRUCTURE.md).

## Why Project Done?

Writing code is only part of the work you delegate. You may still find yourself asking the same questions on every task.

- **“Why did it start coding? We were still discussing the design.”** Agree on the plan and explicitly authorize implementation. You can do both in one reply.
- **“Why am I explaining this again?”** When a chat gets long or a different agent takes over, recover the decision, its rationale and the next step from the same record.
- **“Which version passed those tests?”** Tie review findings and test results to the exact change, including new files. Recheck what a later fix could invalidate.
- **“Could I debug this myself next month?”** Follow a concrete example through the code, see where it can fail and find the test that would catch it.

## How it works

```mermaid
flowchart TD
  A[You describe the task] --> B[Exec checks the code and proposes acceptance cases]
  B --> C{Approve the plan and authorize the work?}
  C -->|Revise| B
  C -->|Yes| D[Implement, test and self-review]
  D --> E[Independent review when needed and available]
  E -->|Issues found| D
  E --> F[Lead checks the final changes and evidence]
  F --> G[You review the diff and decide what ships]
  B -. Decisions .-> L[(Log)]
  F -. Results and gaps .-> L
  L -. Resume in a new session .-> B
  G -->|On request| R[Retro explains the code and extracts lessons]
```

For a small fix, a short plan, a focused test and self-review may be enough. For a larger change, the lead coordinates the work, gives each workspace one writer and asks a separate reviewer to challenge the implementation. If a decision changes the scope, the agent brings that decision back to you.

## Meet the skills

| Skill | When to use it | What you get |
| --- | --- | --- |
| [`$project-exec`](skills/project-exec/SKILL.md) | “Take this from a requirement to my final review.” | An agreed plan, scoped changes, test evidence, review findings and a guide to the diff. |
| [`$project-log`](skills/project-log/SKILL.md) | “Let another session pick this up tomorrow.” | A short `process.md` with current decisions, owners, blockers and links to supporting evidence. |
| [`$project-retro`](skills/project-retro/SKILL.md) | “Help me understand what we built and what we learned.” | A guided code reading, a project retrospective, an incident analysis or a lesson to try on a future task. |

Install any one skill or combine all three. With your permission, Log keeps the record current as decisions change. Retro works in chat by default. Saving a lesson or incident is a separate choice.

## Quick start

In Codex, start with Exec. The [installation guide](docs/en/guide.md#installation) covers all three skills, manual installation and upgrades.

```text
$skill-installer Install skills/project-exec from the GitHub repository
iamy1m/project-done at ref v1.0.0. Keep any existing installation.
```

Open your project and try a read-only investigation. Substitute a behavior from your own code.

```text
$project-exec The order list shows a dash when the quantity is zero.
Trace the value to the formatter. Which other values are affected?
Propose the smallest fix and acceptance cases. Read only. Wait for me.
```

Look for the line that treats zero as missing and examples that distinguish zero from an absent value. If the plan fits, you can authorize the rest in one reply.

```text
Zero is a valid quantity. I approve the missing-value check.
Implement it in the formatter and its tests. Run the local tests,
review the diff and fix issues within scope. Stop at my review.
No commits, external calls or deployment.
```

## Using the port outside Codex

The original project is a Codex skill package — its guide asks for a Codex client with Agent Skills, installs into `$HOME/.agents/skills/`, and the skills are invoked with `$project-exec` / `$project-log` / `$project-retro`. It does not claim support for Claude Code or Cursor.

This repository also includes an **agent-agnostic Python port**. The rulebook is a Python package with a CLI and an importable API; any agent that can run a shell command can use it.

| Environment | How to use |
| --- | --- |
| Claude Code | `pip install -e .`, then call `python -m project_done ...` from the terminal. Load `AGENT.md` as a project instruction file if your setup supports one. |
| Cursor | Same CLI from the integrated terminal; add `AGENT.md` to project rules so the agent knows the stopping-point and permission conventions. |
| Any other agent | Import the API (`ENGINE`, `AgentAdapter`) or call the CLI. |
| No agent | The CLI and API are still a queryable rulebook. |

| Codex command | Python-port equivalent |
| --- | --- |
| `$skill-installer Install ...` | `pip install -e .` |
| `$project-exec` | `python -m project_done rules project-exec`, `plan`, `decide` |
| `$project-log` | `python -m project_done doc project-log SKILL.md` |
| `$project-retro` | `python -m project_done doc project-retro SKILL.md`, `agent-plan` |

See [STRUCTURE.md](STRUCTURE.md) for the full command list and the reserved end-to-end agent test interface.

## Real-world scenarios

**Three tests passed. The customer still saw the wrong answer.** In the [order cancellation example](examples/README.md#feature-walkthrough), payment clears just before cancellation. The order stays paid, yet the handler tells the customer it was cancelled. An independent reviewer spots what all three tests missed. The developer reproduces the bug by making payment win the race in a test.

| Situation | What to ask |
| --- | --- |
| [Feature development](examples/README.md#feature-walkthrough) | Which outcome should the customer see if payment wins? Agree on that before implementation. |
| [Small bug](examples/README.md#small-bug) | Can we prove the fix with three formatter inputs and skip the project record? |
| [Incident investigation](examples/README.md#production-incident) | Which redacted event would tell us whether the first request or a retry changed the order? |
| [Multi-agent handoff](examples/README.md#5-pick-up-in-another-session) | Who owns the next edit, and do the previous tests still cover this version? |
| [Code walkthrough](docs/en/guide.md#3-learn-how-it-works) | Follow one exported row. Where could it disappear, and which test would notice? |

If you installed Log and Retro, try these two questions on the same feature. The first helps you resume work. The second helps you understand the implementation.

```text
$project-log Read the existing cancellation record and current code.
What response did we agree on if payment wins? Which tests still apply
to this version, and what remains unverified? Read only.
```

```text
$project-retro Walk me through the cancellation code. How can zero
writes mean either that the order was already cancelled or that payment
won the race? Which test should I read first? Explain in chat only.
```

## Design principles

**Less supervision. More understanding.**

- **Human decisions.** You own the requirements, consequential tradeoffs and final acceptance.
- **Agent autonomy.** Once authorized, agents work through fixes and rechecks to the agreed stopping point.
- **Persistent context.** A readable Markdown record keeps decisions useful beyond a single chat.
- **Independent review.** A reviewer who did not design or implement the change challenges its assumptions. The handoff names any review that could not happen.
- **Continuous learning.** Turn a failure into a question you can use on the next project, with clear limits on when the lesson applies.
- **Modular design.** Each skill works independently, even without a custom `AGENTS.md`.

## Documentation

[User guide](docs/en/guide.md) · [Configuration](docs/en/guide.md#configuration) · [Worked examples](examples/README.md) · [简体中文手册](docs/zh-CN/guide.md) · [Logos](assets/brand) · [Changelog](CHANGELOG.md)

## FAQ

**Do the skills run in the background or lock files?** No. They are instructions for Codex. Agent availability, isolation and access controls depend on your tools. Keep private records outside public repositories.

**Does approval include pushing or deploying?** Only when you explicitly authorize those steps. A change ready for human review may still need integration testing.

**Can I use another language or switch models?** The skills are maintained in English. Replies and records can follow your language. When switching models, start by checking the record against the current code. Behavior can vary by model.

## Contributing

Found a case where an agent started too early or missed a handoff? Share a small, fictional reproduction with the expected stopping point. See [Contributing](CONTRIBUTING.md).

## License

[MIT](LICENSE)
