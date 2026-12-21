"""Markdown-driven command runner.

Feed a Markdown file (for example ``STRUCTURE.md``) to this module and it
will extract fenced shell code blocks and run their commands. This is the
"throw the md at Python and let it run" capability: the document becomes the
source of truth for what to execute.

Safety model
------------
* ``dry-run`` is the default mode — nothing is executed unless ``--run`` is
  given explicitly.
* Comment lines (``# ...``) and shell prompts (``$ ...``) are ignored.
* Lines containing placeholders such as ``<command>`` or ``...`` are marked
  ``placeholder`` and never executed; they are templates, not commands.
* Commands run with ``shell=True`` in a chosen working directory. Output and
  exit status are captured and reported per command.

Usage::

    python -m project_done run-md STRUCTURE.md --mode list
    python -m project_done run-md STRUCTURE.md --mode dry-run
    python -m project_done run-md STRUCTURE.md --mode run --cwd .
"""

from __future__ import annotations

import re
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

# Languages whose fenced blocks are treated as runnable shell.
SHELL_LANGUAGES = {"bash", "sh", "shell", "zsh", "console", "shell-session"}

_FENCE_RE = re.compile(r"^\s*```\s*([\w+-]*)\s*$")
_PLACEHOLDER_RE = re.compile(r"<[^>]+>|\.\.\.")


class CommandStatus:
    READY = "ready"
    COMMENT = "comment"
    PLACEHOLDER = "placeholder"
    EMPTY = "empty"


@dataclass(frozen=True)
class Command:
    """One line extracted from a fenced shell block."""

    text: str
    source_line: int
    language: str
    status: str

    @property
    def runnable(self) -> bool:
        return self.status == CommandStatus.READY


@dataclass
class ParsedBlock:
    """A fenced shell block found in the Markdown."""

    language: str
    start_line: int
    heading: str
    commands: list[Command] = field(default_factory=list)


@dataclass
class RunResult:
    """Outcome of executing one command."""

    command: Command
    returncode: int | None = None
    stdout: str = ""
    stderr: str = ""
    skipped: bool = False
    skip_reason: str = ""

    @property
    def ok(self) -> bool:
        if self.skipped:
            return True
        return self.returncode == 0


def _classify(line: str) -> tuple[str, str]:
    """Return (status, cleaned_text) for a line inside a shell block."""
    stripped = line.strip()
    if not stripped:
        return CommandStatus.EMPTY, ""
    if stripped.startswith("#"):
        return CommandStatus.COMMENT, stripped
    if stripped.startswith("$ "):
        stripped = stripped[2:].strip()
    if _PLACEHOLDER_RE.search(stripped):
        return CommandStatus.PLACEHOLDER, stripped
    return CommandStatus.READY, stripped


def parse_markdown(text: str) -> list[ParsedBlock]:
    """Extract fenced shell blocks and their command lines from Markdown.

    Headings (``# ...``) outside fences are tracked so each block knows which
    section of the document it came from.
    """
    blocks: list[ParsedBlock] = []
    current: ParsedBlock | None = None
    heading = ""

    for lineno, raw in enumerate(text.splitlines(), start=1):
        fence = _FENCE_RE.match(raw)
        if fence:
            lang = fence.group(1).lower()
            if current is None:
                if lang in SHELL_LANGUAGES:
                    current = ParsedBlock(language=lang, start_line=lineno, heading=heading)
                # Non-shell fence (e.g. ```text) is ignored entirely.
            else:
                blocks.append(current)  # closing fence
                current = None
            continue

        if current is not None:
            status, cleaned = _classify(raw)
            if status != CommandStatus.EMPTY:
                current.commands.append(
                    Command(cleaned, lineno, current.language, status)
                )
        elif raw.lstrip().startswith("#"):
            heading = raw.lstrip("# ").strip()

    # Unterminated fence: keep what we have.
    if current is not None:
        blocks.append(current)

    return blocks


def collect_commands(blocks: list[ParsedBlock]) -> list[Command]:
    """Flatten all commands from all blocks in document order."""
    return [cmd for block in blocks for cmd in block.commands]


def list_commands(blocks: list[ParsedBlock]) -> str:
    """Render a human-readable inventory of extracted commands."""
    lines: list[str] = []
    for block in blocks:
        lines.append(f"## {block.heading or '(top)'}  [{block.language}] line {block.start_line}")
        for cmd in block.commands:
            marker = {
                CommandStatus.READY: "RUN ",
                CommandStatus.COMMENT: "NOTE",
                CommandStatus.PLACEHOLDER: "SKIP",
                CommandStatus.EMPTY: "    ",
            }[cmd.status]
            lines.append(f"  {marker} L{cmd.source_line}: {cmd.text}")
        lines.append("")
    return "\n".join(lines).rstrip()


def dry_run(blocks: list[ParsedBlock]) -> str:
    """Show exactly which commands would execute, without running them."""
    ready = [c for c in collect_commands(blocks) if c.runnable]
    if not ready:
        return "DRY RUN: no executable commands found."
    lines = ["DRY RUN — the following commands would be executed in order:"]
    for i, cmd in enumerate(ready, start=1):
        lines.append(f"  {i}. {cmd.text}")
    lines.append(f"\n{len(ready)} command(s). Nothing was executed.")
    return "\n".join(lines)


def run_commands(
    blocks: list[ParsedBlock],
    cwd: Path | str = ".",
    timeout: int = 300,
) -> list[RunResult]:
    """Execute all runnable commands in order and return their results.

    Placeholder and comment lines are recorded as skipped. Execution stops at
    the first failing command, mirroring ``set -e`` semantics of a shell
    script, so a later command never runs on a broken precondition.
    """
    results: list[RunResult] = []
    cwd = str(cwd)

    for cmd in collect_commands(blocks):
        if not cmd.runnable:
            results.append(
                RunResult(cmd, skipped=True, skip_reason=cmd.status)
            )
            continue

        try:
            proc = subprocess.run(
                cmd.text,
                shell=True,
                cwd=cwd,
                capture_output=True,
                text=True,
                timeout=timeout,
                errors="replace",
            )
            results.append(
                RunResult(cmd, proc.returncode, proc.stdout, proc.stderr)
            )
        except subprocess.TimeoutExpired as exc:
            results.append(
                RunResult(
                    cmd,
                    returncode=-1,
                    stderr=f"TIMEOUT after {timeout}s",
                )
            )
        if results[-1].returncode not in (0, None):
            # Stop on first real failure; remaining commands are not attempted.
            break

    return results


def format_results(results: list[RunResult]) -> str:
    """Render execution results as a readable report."""
    lines: list[str] = []
    for result in results:
        if result.skipped:
            lines.append(f"SKIPPED [{result.skip_reason}] {result.command.text}")
            continue
        status = "OK" if result.ok else "FAIL"
        lines.append(f"[{status}] rc={result.returncode} {result.command.text}")
        if result.stdout.strip():
            for out_line in result.stdout.rstrip().splitlines():
                lines.append(f"    | {out_line}")
        if result.stderr.strip():
            for err_line in result.stderr.rstrip().splitlines():
                lines.append(f"  ! {err_line}")
    passed = sum(1 for r in results if r.ok and not r.skipped)
    failed = sum(1 for r in results if not r.ok)
    skipped = sum(1 for r in results if r.skipped)
    lines.append(f"\nSummary: {passed} passed, {failed} failed, {skipped} skipped.")
    return "\n".join(lines)


def run_markdown_file(
    path: Path | str,
    mode: str = "dry-run",
    cwd: Path | str | None = None,
) -> str:
    """High-level entry point: parse a Markdown file and act on its commands.

    ``cwd`` defaults to the Markdown file's parent directory so relative
    commands (like ``pip install -e .``) resolve against the document's
    project root.
    """
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Markdown file not found: {path}")

    text = path.read_text(encoding="utf-8")
    blocks = parse_markdown(text)

    if mode == "list":
        return list_commands(blocks)
    if mode == "dry-run":
        return dry_run(blocks)
    if mode == "run":
        workdir = cwd if cwd is not None else path.parent
        results = run_commands(blocks, cwd=workdir)
        return format_results(results)
    raise ValueError(f"Unknown mode: {mode!r} (use list | dry-run | run)")
