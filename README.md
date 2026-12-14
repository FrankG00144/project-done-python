<h1 align="center">Project Done</h1>
<p align="center"><strong>You decide. Agents execute. Knowledge stays.</strong></p>
<p align="center">
  English · <a href="./README.zh-CN.md">简体中文</a> ·
  <a href="./docs/en/guide.md">User guide</a> ·
  <a href="./examples/README.md">Worked examples</a> ·
  <a href="./LICENSE">MIT</a>
</p>

**Project Done is a set of three skills for Codex.** Agree on how a change should work, let an agent implement and check it, then pick up the next session with a record of what changed and why.

Suppose a customer cancels an order while a payment is settling. The service returns success. Three tests pass. **Did the order actually change state?** The answer depends on which operation won, which version you checked, and what the tests observed. Those details often disappear when the conversation ends.

Project Done grew out of that gap. It puts the decision in front of you, asks the agent to verify the observable result, and keeps enough evidence for the next developer to challenge it.

## Pick a starting point

| If you want to… | Use | What you get |
| --- | --- | --- |
| Turn a request into a change you can review | [`$project-exec`](skills/project-exec/SKILL.md) | A plan, acceptance cases, scoped implementation, verification and a reading order for the diff |
| Resume work without replaying the whole chat | [`$project-log`](skills/project-log/SKILL.md) | A short Markdown entry point with current decisions, owners, evidence and the next open question |
| Understand a change or learn from an incident | [`$project-retro`](skills/project-retro/SKILL.md) | A walkthrough, a retrospective or a lesson you can check against future code |

Install any one of them. Add the others when you need continuity or a closer look at the work.

## Try it in one session

In Codex, ask the skill installer to install just the execution skill from the tagged release.

```text
$skill-installer Install the skill at skills/project-exec from the GitHub
repository iamy1m/project-done at ref v1.0.0. Keep any existing installation.
```

Open your project and try a read-only investigation. Replace the example with a behavior you care about.

```text
$project-exec A customer can cancel an unpaid order. What happens
if payment clears during cancellation? Trace the current code.
Give me a proposed change and one test that could disprove it.
Keep this read-only. Wait for my decision.
```

Look for a code location, an observable result and a decision you can make. When the plan is clear, you can authorize the work in one reply.

```text
I approve the plan. Implement it in the service and its tests.
Run local tests, review the diff and fix issues within scope.
Stop at my review. No commits, external calls or deployment.
```

[Install all three or upgrade from an older skill](docs/en/guide.md#installation) · [Follow the full cancellation example](examples/README.md#feature-walkthrough)

## How work moves between sessions

```mermaid
flowchart TD
  A[Task or incident] --> B[Exec investigates and proposes a plan]
  B --> C{You approve the plan and authorize changes?}
  C -->|Revise| B
  C -->|Yes| D[Implement, verify and review]
  D --> E[You review the evidence and the diff]
  B -. Decisions .-> F[(Log / Markdown)]
  D -. Evidence .-> F
  F -. Resume .-> B
  E -->|On request| G[Retro explains the change or extracts a lesson]
  G -. Check against current code .-> B
```

- **Your approval sets the scope.** You can approve a plan and authorize implementation together. A request for analysis stays at analysis. Commits, releases and operations on external systems have separate boundaries.
- **Small changes stay small.** A one-line fix can use a one-sentence plan and a focused check. Formal work calls for an independent review where available. The handoff says which checks actually ran.
- **A record travels with the task.** Give one coordinator permission to maintain a private record across sessions. Unresolved questions and superseded decisions stay visible. A new session checks the current code before relying on it.
- **Lessons have a shelf life.** Retro can explain the implementation or recover a previous incident. Exec checks whether the same conditions still hold today.

## Where to go next

[Installation and usage](docs/en/guide.md) · [Configuration and FAQ](docs/en/guide.md#configuration) · [Small bug](examples/README.md#small-bug) · [Production incident](examples/README.md#production-incident) · [Contributing](CONTRIBUTING.md) · [Changes](CHANGELOG.md)

The skills are Markdown instructions. They provide no background service, file lock or access control. Independent review depends on available agents. Keep permissions in your tools, keep private records outside public repositories, and check results before releasing. The instructions are maintained in English. Replies and records can follow your language.

Released under the [MIT License](LICENSE).
