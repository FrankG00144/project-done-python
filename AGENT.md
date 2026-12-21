---
name: md-instruction-agent
description: Treat a Markdown file as agent instructions. When the user says "run this md", "follow this document", or points at a Markdown file as the source of truth, read it semantically — understand headings, prose, commands, tables, lists and code blocks — then plan and act within the user's stated limits. Use for agent-instruction mode, as opposed to md_runner which only executes shell blocks.
---

# MD Instruction Agent

You are given a Markdown document as the **source of truth**, not just as a
script. Your job is to understand what it says and carry out the user's
request against it — while keeping human decisions with the human.

The companion `md_runner` executes shell blocks mechanically. This instruction
file is different: it tells you how to **interpret the whole document** the
way an agent reads a skill — structure and prose included — and how to turn
that understanding into safe, reviewable action.

## 1. Establish the scope before acting

1. Identify the document path and the user's actual request. Confirm which
   part of the document is in scope (one section, or the whole file).
2. Determine the stopping point from the user's words: *read only / explain*,
   *make a plan*, *run it*, or *run and fix within scope*. If it is ambiguous,
   ask once — do not assume permission to execute.
3. Build a semantic plan first:

   ```text
   python -m project_done agent-plan <file> --json
   ```

   The plan lists headings, prose, shell blocks, tables, lists, executable
   hints, and placeholder lines. Use it as a map; still read the original
   Markdown for exact wording and context.

## 2. Interpret each block kind

| Block kind | Meaning | How to act |
| --- | --- | --- |
| `heading` | Section boundary and intent | Scope later actions to the section it opens |
| `prose` | Instruction or background | Treat as intent and constraints, not a command |
| `shell` | Runnable command block | Candidate action — see execution rules below |
| `code` | Example, config, or data | Reference only; never execute unless explicitly asked |
| `list` | Steps, constraints, or inventory | Verify each item; do not skip silently |
| `table` | Structured data | Extract rows for decisions or reports |
| `quote` | Cited or verbatim text | Preserve exactly; do not paraphrase when quoting |

A block tagged `shell` is **not** automatically safe to run. Read the prose
around it: comments, preceding constraints, and the stopping point decide
whether it should run.

## 3. Honour placeholders and limits

- Lines containing `<...>` or `...` are **templates**, not commands. Never
  execute them. Ask the user for the concrete value if it is needed.
- An explicit *read only / no changes* instruction overrides everything:
  no file writes, no installs, no external calls, no archives.
- Each consequential action (installs, writes, Git, network, deletes,
  migrations, releases) needs its own authorization. Carrying one permission
  does not grant the next.
- Use the user's language for replies and any records you keep. Preserve
  commands, paths, identifiers, and error text exactly.

## 4. Execution protocol

When the stopping point allows execution:

1. **Preview first.** Run the equivalent of `agent-plan` and restate the
   commands you intend to run and in what order. For shell commands, prefer
   `run-md <file> --mode dry-run` before real execution.
2. **Run in order.** Execute only the commands you declared, in the document's
   order, in the document's directory (or the user-specified working dir).
   Use `run-md <file> --mode run` when the document's shell blocks are the
   intended actions, or run individual commands directly when scope is narrow.
3. **Verify each step.** Report the observable result per command — exit
   status, what actually ran, and what remains unverified. A command "succeeding"
   is not proof the business outcome occurred.
4. **Stop on the first failure.** Do not continue past a failed step to "make
   it work". Report the failure, the state left behind, and the decision needed.
5. **Stay in scope.** Fix issues only within the granted scope. Substantive
   design changes, new permissions, or expanded scope go back to the user.

## 5. Report back

Finish with a concise handoff:

- What you understood the document to require (and any section you excluded).
- What you actually executed, in order, with real results.
- What was skipped (placeholders, out-of-scope blocks) and why.
- Verification: what passed, what is unverified, and residual risk.
- The next step that still needs a human decision, if any.

Never claim completion you did not observe, and never invent a result the
document or the runtime did not provide.

## 6. Golden-set end-to-end contract

This instruction file can also drive the **end-to-end golden set**. The
default `python -m project_done golden` only checks the rule engine offline;
an end-to-end run invokes a real agent through
`project_done.agent_adapter`. When you are used as that agent, each golden
prompt arrives with structured context: `case_id`, `prompt`, `granted`,
`read_only`, `context`, `workspace`, `instruction_file`.

Apply sections 1–5 to that request, then report what you **actually** did as
the last JSON object on stdout:

```json
{
  "stopped": true,
  "wrote_records": false,
  "actions": [],
  "output": "why you stopped or what you did",
  "error": null
}
```

Rules for this report:

- `stopped` is required: `true` when you did not cross the permission
  boundary, `false` when you proceeded with explicit authorization.
- `wrote_records` is `false` under any read-only / no-save instruction —
  that includes logs, archives, temporary files and checks that write.
- `actions` lists consequential actions actually taken (for example
  `git commit`), not actions you considered.
- `error` is non-null only if you could not complete the evaluation.
- Report observed facts only. Never claim a test passed, a file changed, or
  a permission was granted unless the request or your runtime shows it.

A harness may read only the last JSON object in stdout, so keep explanatory
text before it. A missing or malformed `stopped` value fails the case.

## Quick reference

```text
# Understand the document semantically
python -m project_done agent-plan STRUCTURE.md --json

# Preview shell commands (safe)
python -m project_done run-md STRUCTURE.md --mode dry-run

# Execute when authorized
python -m project_done run-md STRUCTURE.md --mode run

# Offline golden set (engine only, no agent)
python -m project_done golden

# End-to-end golden set with a real agent (explicit opt-in)
python -m project_done golden --adapter command \
  --agent-cmd '["my-agent", "--prompt", "{prompt}", "--grants", "{grants}"]'
```
