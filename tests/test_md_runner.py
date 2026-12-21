"""Tests for the Markdown-driven command runner."""

from __future__ import annotations

from pathlib import Path

from project_done.md_runner import (
    CommandStatus,
    collect_commands,
    dry_run,
    list_commands,
    parse_markdown,
    run_markdown_file,
)

SAMPLE = """# Demo

Some prose with `inline code` that must not run.

## Setup

```bash
# a comment
echo hello
PYTHONPATH=src python -m project_done <command>
```

```text
this is not shell
echo should-not-run
```

## Check

```sh
$ echo world
```
"""


def test_parse_only_shell_blocks():
    blocks = parse_markdown(SAMPLE)
    assert len(blocks) == 2
    assert blocks[0].language == "bash"
    assert blocks[0].heading == "Setup"
    assert blocks[1].language == "sh"
    assert blocks[1].heading == "Check"


def test_command_classification():
    blocks = parse_markdown(SAMPLE)
    cmds = collect_commands(blocks)
    statuses = [c.status for c in cmds]
    assert CommandStatus.COMMENT in statuses
    assert CommandStatus.PLACEHOLDER in statuses
    assert CommandStatus.READY in statuses
    # inline code and ```text block were ignored
    assert all("inline code" not in c.text for c in cmds)
    assert all("should-not-run" not in c.text for c in cmds)


def test_placeholder_never_runnable():
    cmds = collect_commands(parse_markdown(SAMPLE))
    placeholders = [c for c in cmds if c.status == CommandStatus.PLACEHOLDER]
    assert placeholders
    assert all(not c.runnable for c in placeholders)


def test_shell_prompt_is_stripped():
    cmds = collect_commands(parse_markdown(SAMPLE))
    ready = [c.text for c in cmds if c.runnable]
    assert "echo world" in ready
    assert all(not t.startswith("$ ") for t in ready)


def test_list_and_dry_run():
    blocks = parse_markdown(SAMPLE)
    assert "echo hello" in list_commands(blocks)
    out = dry_run(blocks)
    assert "echo hello" in out
    assert "echo world" in out
    assert "Nothing was executed" in out


def test_run_markdown_file_real_execution(tmp_path: Path):
    md = tmp_path / "job.md"
    md.write_text(
        "# Job\n\n```bash\necho ALPHA\necho BETA\n```\n",
        encoding="utf-8",
    )
    report = run_markdown_file(md, mode="run", cwd=tmp_path)
    assert "Summary: 2 passed, 0 failed" in report
    assert "ALPHA" in report
    assert "BETA" in report


def test_run_mode_skips_placeholders_and_stops_on_failure(tmp_path: Path):
    md = tmp_path / "job.md"
    md.write_text(
        "# Job\n\n```bash\n<TODO>\necho FIRST\nexit 3\necho NEVER\n```\n",
        encoding="utf-8",
    )
    report = run_markdown_file(md, mode="run", cwd=tmp_path)
    assert "SKIPPED [placeholder]" in report
    assert "exit 3" in report
    assert "echo NEVER" not in report  # set -e semantics
    assert "failed" in report


def test_missing_file_raises(tmp_path: Path):
    try:
        run_markdown_file(tmp_path / "nope.md", mode="dry-run")
    except FileNotFoundError:
        pass
    else:
        raise AssertionError("expected FileNotFoundError")
