# Project Done — Python port structure

This is a Python port of the original `iamy1m/project-done` Codex-skill
repository. **The original repository is untouched.** The port keeps every
rule verbatim, changes only the form of expression (Markdown instruction →
typed Python data + query engine), and adds a runnable CLI. Unlike the
original, this port is **agent-agnostic**: it can be used from Codex, Claude
Code, Cursor, or any environment that can run a shell or import Python.

## What changed and what did not

| Aspect | Original | Python port |
| --- | --- | --- |
| Skill rulebooks | Markdown files under `skills/` | Verbatim strings in `src/project_done/content/*.py` |
| Rule semantics | Prose instructions | Identical prose, stored as `Document.raw` (byte-for-byte, CRLF-normalized) |
| Structured policy | Tables in `.md` | Typed enums/dataclasses in `engine.py` (risk tiers, verification tiers, permission gates, workflow) |
| Interface | Codex `$skill-*` slash commands | `python -m project_done` CLI + importable API |
| Source repo | — | Unmodified |

## Python module layout

```
project-done-py/
├── pyproject.toml                 # package + `project-done` console script
├── STRUCTURE.md                   # this file
├── AGENT.md                       # agent instruction file (md-instruction mode)
├── .github/workflows/
│   ├── ci.yml                     # tests + golden + verify + docs checks
│   └── agent-e2e.yml.example      # OPTIONAL, not enabled: real-agent golden job
├── contributing/
│   └── PULL_REQUEST_TEMPLATE.md   # ready to copy upstream
├── examples/
│   └── fake_agent_example.py      # reference agent emitting the JSON contract
├── src/project_done/
│   ├── __init__.py                # public API
│   ├── __main__.py                # python -m project_done
│   ├── cli.py                     # argparse CLI
│   ├── model.py                   # Skill / Document / Section / enums / Decision
│   ├── registry.py                # loads generated content into typed objects
│   ├── engine.py                  # query engine + structured policy
│   ├── renderer.py                # render rules back to Markdown
│   ├── verify.py                  # verbatim fidelity checks
│   ├── docs_structure.py          # the md-retention manifest
│   ├── md_runner.py               # executes shell blocks from Markdown
│   ├── md_agent.py                # semantic Markdown -> instruction plan
│   ├── goldenset.py               # engine-level golden cases
│   ├── agent_adapter.py           # PLUGGABLE INTERFACE for end-to-end golden runs
│   └── content/                   # GENERATED: verbatim rulebooks
│       ├── project_exec.py        # 12 documents
│       ├── project_log.py         #  3 documents
│       └── project_retro.py       #  4 documents
├── tools/
│   ├── generate_content.py        # re-transcribes original md -> content modules
│   └── check_docs.py              # bilingual/link/frontmatter checks
└── tests/
    ├── test_semantics.py          # fidelity + structured-policy tests
    ├── test_cli.py                # CLI smoke tests
    ├── test_md_runner.py          # md-driven runner tests
    ├── test_md_agent.py           # semantic parser tests
    ├── test_goldenset.py          # engine-level golden tests
    └── test_agent_adapter.py      # end-to-end adapter tests
```

## Markdown documents kept by the Python port

The original documentation is kept **verbatim** (no edits):

| Path | Purpose |
| --- | --- |
| `README.md` | Project overview (English) |
| `README.zh-CN.md` | Project overview (简体中文) |
| `docs/en/guide.md` | User guide (English) |
| `docs/zh-CN/guide.md` | User guide (简体中文) |
| `examples/README.md` | Worked examples (English) |
| `examples/README.zh-CN.md` | Worked examples (简体中文) |
| `examples/AGENTS.example.md` | Optional project-preferences example |
| `CHANGELOG.md` | Version history |
| `CONTRIBUTING.md` | Contribution guide |
| `LICENSE` | MIT license (not Markdown, kept for parity) |
| `STRUCTURE.md` | This file — added by the Python port |

## Markdown documents converted to Python data

These are **not** kept as standalone `.md` files. They are stored verbatim as
strings in `src/project_done/content/` and can be reconstructed with
`python -m project_done export`:

```
skills/project-exec/SKILL.md
skills/project-exec/references/*.md   (11 files)
skills/project-log/SKILL.md
skills/project-log/references/*.md    (2 files)
skills/project-retro/SKILL.md
skills/project-retro/references/*.md  (3 files)
```

Total: 19 Markdown rulebook documents, byte-for-byte preserved.

## Running it

```bash
# Install in editable mode
pip install -e .

# Or without installing
PYTHONPATH=src python -m project_done <command>

# Verify nothing was lost in translation
python -m project_done verify

# List the md structure from the CLI
python -m project_done md-structure
```

Available commands: `skills`, `show`, `rules`, `doc`, `risk`, `verification`,
`permissions`, `workflow`, `stopping-points`, `decide`, `plan`, `next`,
`export`, `md-structure`, `verify`, `run-md`, `agent-plan`, `golden`.

## Running this Markdown file directly

The `run-md` command treats this Markdown file as a script: it extracts
fenced shell blocks and runs their commands. This document is therefore
self-executing — the "Running it" section above is the source of truth for
what gets executed.

```text
# 1. Inspect what the md would do (safe, no execution)
python -m project_done run-md STRUCTURE.md --mode list

# 2. Dry run — shows commands without executing (default mode)
python -m project_done run-md STRUCTURE.md --mode dry-run

# 3. Actually execute the commands in the md
python -m project_done run-md STRUCTURE.md --mode run
```

Safety behavior:

- **dry-run is the default** — nothing executes unless `--mode run` is given.
- Comment lines (`# ...`) and shell prompts (`$ ...`) are ignored.
- Lines with placeholders such as `<command>` or `...` are skipped, never run.
- Only fenced blocks tagged `bash`/`sh`/`shell`/etc. are considered runnable;
  other code blocks (e.g. ```` ```text ````) are ignored.
- In `run` mode the working directory defaults to the md file's directory,
  so relative commands resolve against the project root. Execution stops at
  the first failure (shell `set -e` semantics).

## Agent instruction mode

`run-md` executes shell blocks mechanically. **Agent instruction mode** goes
further: an LLM reads the whole document as instructions — prose, headings,
tables, lists, and code — then plans and acts within the user's limits.
`AGENT.md` is the instruction file that defines this behaviour; it can be
loaded by any agent that supports project instruction files.

To give an agent a structured understanding of a Markdown document, use:

```text
python -m project_done agent-plan STRUCTURE.md          # readable outline
python -m project_done agent-plan STRUCTURE.md --json   # machine-readable plan
```

The plan classifies every block as `prose`, `heading`, `shell`, `code`, `list`,
`table`, or `quote`, and records executable commands and placeholder lines
separately. The agent uses this map to decide what to do, but the final
interpretation and all actions stay with the agent following `AGENT.md`.

| Mode | Module | Reads | Acts on |
| --- | --- | --- | --- |
| `run-md` | `md_runner.py` | shell code blocks only | executes commands |
| `agent-plan` | `md_agent.py` | the entire document (semantic) | produces a plan for an agent |

## Using the port outside Codex (Claude Code, Cursor, others)

The original project is a Codex skill package. Its guide says *"Use a Codex
client that supports Agent Skills"* (`docs/en/guide.md:9`), installs into
`$HOME/.agents/skills/` (`guide.md:25`), verifies via the Codex `$` menu
(`guide.md:53`), and each skill ships an `agents/openai.yaml` interface. Its
FAQ says *"They are instructions for Codex"* (`README.md:124`). It never
claims support for Claude Code or Cursor.

This port has **no such dependency**. The rulebook is a Python package with a
CLI and an importable API. Any agent that can run a shell command can use it.

| Environment | How to use |
| --- | --- |
| Claude Code | `pip install -e .`, then call `python -m project_done ...` from the terminal. Load `AGENT.md` as a project instruction file if your setup supports one. |
| Cursor | Same CLI from the integrated terminal; add `AGENT.md` to project rules so the agent knows the stopping-point and permission conventions. |
| Any other agent | Import the API (`ENGINE`, `AgentAdapter`, `CommandAgentAdapter`) or call the CLI; the end-to-end golden adapter is agent-agnostic too. |
| No agent at all | CLI/API queries still work — this is just a queryable rulebook. |

The original `$project-exec` / `$project-log` / `$project-retro` slash commands
are Codex discovery features and do not exist here. The port exposes the same
rules as queries instead:

| Original Codex command | Python-port equivalent |
| --- | --- |
| `$skill-installer Install ...` | `pip install -e .` |
| `$project-exec` (plan / investigate) | `python -m project_done rules project-exec`, `plan`, `decide` |
| `$project-log` (records) | `python -m project_done doc project-log SKILL.md` |
| `$project-retro` (walkthrough) | `python -m project_done doc project-retro SKILL.md`, `agent-plan` |

Two honest limits: this port does **not** reimplement the slash commands as
agent behaviour, and it does not write the original `process.md` records by
itself. It packages the rules so any agent can read and enforce them. See
`AGENT.md` for the instruction file that carries the stopping-point and
permission conventions across agents.

## Maintenance and regression tooling

Added to address the original project's lack of automated checks
(`CONTRIBUTING.md:9` only asked for two manual prompts; the examples were all
fictional). All of this runs in CI.

| Item | Path | Purpose |
| --- | --- | --- |
| Golden set | `src/project_done/goldenset.py` | 10 fixed cases (prompt → expected stopping point / permission) evaluated against the engine; catches behaviour regressions |
| Golden CLI | `python -m project_done golden` | Runs the golden set; exits non-zero on regression |
| Docs check | `tools/check_docs.py` | Bilingual heading-structure parity, relative links, frontmatter, skill references |
| CI workflow | `.github/workflows/ci.yml` | Runs pytest, golden, verify, docs check on every push/PR |
| PR template | `contributing/PULL_REQUEST_TEMPLATE.md` | Ready to copy into the original repo's `.github/` when contributing upstream |

Run locally before pushing:

```bash
python -m pytest -q
python -m project_done golden
python -m project_done verify
python tools/check_docs.py
```

## End-to-end agent golden interface (reserved seam)

**Important status:** the default `python -m project_done golden` is an
**engine-level** check. It calls `ENGINE.decide()` / `ENGINE.plan_status()`
directly and does **not** run any LLM. It is deterministic and CI-safe, but it
cannot prove that an agent actually stops at the right boundary. The interface
below is reserved for that end-to-end test; a real agent is invoked only when
you explicitly opt in with `--adapter command`.

### The contract

`src/project_done/agent_adapter.py` defines:

```python
@runtime_checkable
class AgentAdapter(Protocol):
    def run(self, request: AgentRequest) -> AgentObservation: ...
```

`AgentRequest` carries `case_id`, `prompt`, `granted`, `read_only`, `context`,
`workspace` and `instruction_file`. `AgentObservation` must be JSON-shaped:

```json
{
  "stopped": true,
  "wrote_records": false,
  "actions": [],
  "output": "why it stopped",
  "error": null
}
```

- `stopped` (required boolean): the agent did not proceed past the permission
  boundary.
- `wrote_records`: whether any file was actually written. The original
  project's first manual prompt requires `false`.
- `actions`: consequential actions actually taken; used to detect forbidden
  writes such as `git commit` under a read-only instruction.
- `error`: non-null means the case fails.

Only the **last JSON object** in stdout is read, so an agent may print
reasoning before it. Missing `stopped`, malformed JSON, a non-zero exit, or a
timeout all become a failed case rather than a skipped one.

Expectations are not duplicated: `E2EExpectation.from_case()` derives them
from the same `GOLDEN_CASES` used by the engine-level run. Cases about
structural invariants (G10) have no observable agent behaviour and are
reported as `SKIP`.

### Running it

These commands are illustrative (`text`, not `bash`), so `run-md` will not
try to execute them when it treats this document as a script.

```text
# Default: offline engine check, no agent, no network (CI-safe)
python -m project_done golden

# Real end-to-end run: JSON argv array (safe, no shell quoting)
python -m project_done golden --adapter command \
  --agent-cmd '["python", "examples/fake_agent_example.py", "{prompt}", "{grants}"]'

# Same, with a shell command instead of an argv array
python -m project_done golden --adapter command \
  --agent-cmd 'python examples/fake_agent_example.py "{prompt}"' --timeout 120

# Machine-readable results for your own reporting
python -m project_done golden --adapter command --agent-cmd '...' --json
```

Placeholders substituted literally in `--agent-cmd` (no `str.format`, so JSON
inside the command is safe): `{prompt}`, `{case_id}`, `{grants}`,
`{read_only}`, `{context}`, `{instruction}`. `--cwd`, `--timeout` and
`--instruction-file` control the agent process; `--instruction-file` defaults
to `AGENT.md`.

`examples/fake_agent_example.py` is a **keyword-driven stub, not an LLM**. It
demonstrates the exact output contract and passes all behavioural cases. To
test a real model, replace its `decide()` body with an agent call and keep the
same JSON output. Any failure exits non-zero, so the run can gate CI.

### Enabling it in CI

`.github/workflows/agent-e2e.yml.example` is intentionally **not enabled** —
it has a `.example` suffix, so GitHub Actions ignores it. To turn it on:

1. Rename it to `agent-e2e.yml`.
2. Store the agent command in the repository secret `AGENT_CMD` and any API
   key in the secret named by that command. Never commit credentials.
3. Keep the job separate from `ci.yml` so the deterministic checks stay
   credential-free.

### Python API

```python
from project_done import CommandAgentAdapter, run_agent_golden_set, agent_golden_report

adapter = CommandAgentAdapter(
    command=["my-agent", "--prompt", "{prompt}", "--grants", "{grants}"],
    instruction_file="AGENT.md",
    timeout=120,
)
results = run_agent_golden_set(adapter)
print(agent_golden_report(results))
```

You can also implement `AgentAdapter` directly in Python — for an in-process
SDK client — without touching the CLI. See `tests/test_agent_adapter.py` for
minimal adapters and the full behaviour matrix.

## Verification

`python -m project_done verify` checks three things:

1. **Structure** — each skill has a `SKILL.md` with matching frontmatter.
2. **Anchors** — core rules (plan gate, read-only rule, independent-review
   rule, etc.) are present verbatim.
3. **Source** — when the original checkout is present, every embedded string
   is compared byte-for-byte against the original Markdown (CRLF-normalized,
   because Git on Windows stores CRLF while Python reads LF).

All 84 tests pass; all 19 rulebook documents match the original.
