# Using Project Done

[Home](../../README.md) · [简体中文](../zh-CN/guide.md) · [Worked examples](../../examples/README.md)

For your first run, choose one task and one stopping point. A good trial is asking Exec to explain a small bug and waiting for its plan. You need no project records, special services or changes to your repository to try that.

## Installation

Use a Codex client that supports [Agent Skills](https://developers.openai.com/codex/skills/). Choose **one** installation method. Each directory inside [skills](../../skills) is a complete skill. Keep its references and metadata together.

### From Codex

If the [skill installer](https://github.com/openai/skills/blob/main/skills/.system/skill-installer/SKILL.md) is available, paste this into Codex. Remove paths for skills you want to skip.

```text
$skill-installer Install these paths from iamy1m/project-done on GitHub
at ref v1.0.0 in my user skills directory. Preserve any existing copies.
skills/project-exec
skills/project-log
skills/project-retro
```

### Manual installation

If you prefer to inspect the files first, download the [v1.0.0 source ZIP](https://github.com/iamy1m/project-done/archive/refs/tags/v1.0.0.zip). Extract it and copy the desired directories from `skills/` into your user skills directory. For example, the execution skill entry point should be `$HOME/.agents/skills/project-exec/SKILL.md`. Project-only installs can use the repository's `.agents/skills/` with the project owner's approval.

Alternatively, run this in a POSIX shell with Git and `mktemp`. The script stops before copying if a destination already exists. The last line of output identifies the temporary checkout for inspection.

```sh
(
  set -eu
  src="$(mktemp -d)"
  git clone --quiet --depth 1 --branch v1.0.0 \
    https://github.com/iamy1m/project-done.git "$src"
  dst="$HOME/.agents/skills"
  set -- project-exec project-log project-retro
  for name do
    if [ -e "$dst/$name" ] || [ -L "$dst/$name" ]; then
      printf 'Already exists: %s\n' "$dst/$name" >&2
      exit 1
    fi
  done
  mkdir -p "$dst"
  for name do
    cp -R "$src/skills/$name" "$dst/"
  done
  printf 'Installed in %s\nSource checkout: %s\n' "$dst" "$src"
)
```

### Check your installation

Open a new turn in Codex and type `$` to find the installed names. If a skill is missing, check for an extra directory level, duplicate names across scopes, or a disabled skill, then restart Codex if needed. Try one of the read-only prompts below. A name in the menu confirms discovery. The answer should also respect the requested stopping point.

### Upgrade, migrate or roll back

1. Identify the active skill directories and any local edits. Back up the old directories outside all skill discovery locations. Move replaced versions out of those locations before installing. Keep private project records separate.
2. Coming from `engineering-workflow` or `project-progress`? Use `$project-exec` for execution and `$project-log` for continuity. Replace any old execution call to `$project-done` with `$project-exec`. Old names in conversation do not install command aliases.
3. Install the selected release. Ask Log to read your existing `process.md` without writing. Verify the current decision and next step. Existing record names, languages and links can stay in place.
4. To uninstall, move the selected skill directories out of discovery. To roll back, restore your backup at the previous scope. Recheck discovery and any explicit references in your instructions. Leave your records intact.

## Configuration

The skills work without a custom `AGENTS.md`. For stable preferences, adapt [this optional example](../../examples/AGENTS.example.md) in your own instructions. Keep private paths and credentials out of public repositories. All three skills use the same English instructions regardless of language. For example, ask “请用中文讲解这次改动，保留原始方法名” for a Chinese explanation with the original identifiers.

The following names are placeholders for private folders you choose. Replace them in prompts. They are not environment variables. A storage location alone grants no write permission.

| What to keep | Typical location | When to use it |
| --- | --- | --- |
| Current task and handoff | `<progress-root>/<project>/process.md` | A decision or its evidence must survive a change of session |
| Standalone investigation | `<progress-root>/issues/<date>-<issue>.md` | A significant problem has no parent project |
| Project retrospective | `<progress-root>/<project>/retro.md` | Compare the original goal with the outcome |
| Personal lesson | `<retro-root>/lessons/<topic>.md` | A conditional rule could help in a different project |
| Incident | `<retro-root>/incidents/<date>-<issue>.md` | Preserve a difficult diagnosis, including unresolved causes |

A single feature can span several repositories. Keep one record for the feature. Split work when it has its own acceptance criteria and can be handed off separately.

## Run a task

### 1. Decide what needs your input

```text
$project-exec The order list shows a dash for zero. Trace the value
from the response to the formatter. Read only. Tell me which values
are affected and propose one small change with acceptance cases.
```

Look for the current behavior, affected scope and a test you can observe. If zero might mean “unknown,” decide the business meaning first. Once settled, you can grant a complete, bounded assignment.

```text
Zero is a valid quantity. I approve the proposed missing-value check.
Implement it in the formatter and its tests. Run local tests, review
and fix within scope. Stop at my review. No commit or external calls.
```

For substantial work, specify who can edit and who can review. Give each workspace one writer. An independent reviewer checks the same version, including new files. After a fix, recheck affected conclusions. If help is unavailable, the handoff should identify the missing review.

### 2. Preserve a decision and resume

Skip records for a quick fix. For a longer task, agree once on the project, location, owner and duration. Record significant changes while work is happening. A session can run out of context without warning.

```text
$project-log Check for an existing order export record. I authorize
the lead in this session to create or update <progress-root>/order-export/
through review. Keep the current decision, why it changed, affected
version, test evidence, blockers and next action. No code changes.
```

In a new session, start by reading. Transfer responsibility explicitly when the earlier assignment has expired. A report that changes someone else's work needs immediate attention. Have one lead reconcile it with the shared record.

```text
$project-log Read <progress-root>/order-export/process.md and pending
handoffs. Check the working copy. Which decision still applies, which
tests describe a different version, and what should happen next?
Read only. Do not archive or update anything.
```

### 3. Learn how it works

```text
$project-retro Walk me through one export from request to downloaded
row. Show me where duplicates could disappear and which test would
notice. Give me three files to read in order. Keep this in chat.
```

For a retrospective, ask what changed between the plan and the result. For an incident, ask which evidence distinguishes competing causes. For a growth review, compare several decisions over time and request one practice to try next. Saving each kind of record needs its own scope. A project log does not authorize saving a lesson.

## Common questions

**Can I ask for diagnosis without granting access?** Yes. Share a redacted symptom and the known version. Ask for the smallest check an authorized operator could perform, the result to look for and what each outcome would mean. See the [incident example](../../examples/README.md#production-incident).

**What if an agent says “done”?** Ask which version was reviewed, what ran and what was actually observed. Compiling tests, running a mock, exercising a live service and releasing a change establish different facts.

**Can the skills keep two writers from colliding?** They guide assignments and handoffs. Isolation, file permissions and concurrency controls come from your tools. Use separate workspaces when edits need to overlap. Stop writes if ownership is unclear.

**Will behavior change with a different model?** It can. Try a read-only task and a handoff first. Use explicit skill names, short acceptance cases and clear limits. Verify that the model stops at the requested point before expanding its scope.
