"""Semantic Markdown parser for agent-instruction mode.

Unlike :mod:`md_runner` (which only extracts shell commands), this module
reads a Markdown document the way an agent would: it identifies headings,
prose, shell blocks, non-shell code blocks, lists, and tables, and turns
them into a structured "instruction plan" that an LLM agent (or a downstream
tool) can consume to decide what to do.

The parser is deliberately conservative: it classifies and quotes, it does
not execute anything. Deciding and acting belongs to the agent following
``AGENT.md``.
"""

from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass, field
from enum import Enum
from pathlib import Path

_FENCE_RE = re.compile(r"^\s*```\s*([\w+-]*)\s*$")
_HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*$")
_SHELL_LANGS = {"bash", "sh", "shell", "zsh", "console", "shell-session"}
_PLACEHOLDER_RE = re.compile(r"<[^>]+>|\.\.\.")


class BlockKind(str, Enum):
    PROSE = "prose"
    HEADING = "heading"
    SHELL = "shell"
    CODE = "code"
    LIST = "list"
    TABLE = "table"
    QUOTE = "quote"


@dataclass
class Block:
    """One semantic block of a Markdown document."""

    kind: BlockKind
    text: str
    line: int
    lang: str = ""
    heading: str = ""
    # Suggested agent action, derived from the block kind (never executed).
    suggested_action: str = ""

    def to_dict(self) -> dict:
        return {
            "kind": self.kind.value,
            "text": self.text,
            "line": self.line,
            "lang": self.lang,
            "heading": self.heading,
            "suggested_action": self.suggested_action,
        }


@dataclass
class InstructionPlan:
    """Structured interpretation of a Markdown document."""

    source: str
    blocks: list[Block] = field(default_factory=list)
    headings: list[str] = field(default_factory=list)
    executable_hints: list[str] = field(default_factory=list)
    placeholder_hints: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "source": self.source,
            "headings": self.headings,
            "blocks": [b.to_dict() for b in self.blocks],
            "executable_hints": self.executable_hints,
            "placeholder_hints": self.placeholder_hints,
            "summary": self.summary(),
        }

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=indent)

    def summary(self) -> str:
        kinds: dict[str, int] = {}
        for block in self.blocks:
            kinds[block.kind.value] = kinds.get(block.kind.value, 0) + 1
        parts = ", ".join(f"{k}={v}" for k, v in sorted(kinds.items()))
        return (
            f"{len(self.blocks)} blocks ({parts}); "
            f"{len(self.headings)} headings; "
            f"{len(self.executable_hints)} executable commands; "
            f"{len(self.placeholder_hints)} placeholder lines"
        )

    def render(self) -> str:
        """Human-readable outline of the plan."""
        lines = [f"# Instruction plan: {self.source}", f"{self.summary()}", ""]
        for block in self.blocks:
            label = block.kind.value.upper()
            lang = f"[{block.lang}]" if block.lang else ""
            lines.append(
                f"L{block.line} {label} {lang} :: {block.heading or '(top)'}"
            )
            preview = block.text.replace("\n", " ⏎ ")
            if len(preview) > 100:
                preview = preview[:97] + "..."
            lines.append(f"    {preview}")
            if block.suggested_action:
                lines.append(f"    -> {block.suggested_action}")
        return "\n".join(lines)


def _suggest(kind: BlockKind, text: str, lang: str) -> str:
    if kind == BlockKind.SHELL:
        return "Agent may run this after confirming scope; prefer dry-run first."
    if kind == BlockKind.CODE:
        return "Reference or example only; do not execute unless explicitly requested."
    if kind == BlockKind.LIST:
        return "Treat items as constraints, steps, or inventory to verify."
    if kind == BlockKind.TABLE:
        return "Treat as structured data; extract rows for decisions or reports."
    if kind == BlockKind.QUOTE:
        return "Treat as cited original text; preserve verbatim."
    if kind == BlockKind.HEADING:
        return "Use to navigate sections; scope later actions to this section."
    return "Background or instruction prose; interpret as intent, not a command."


def parse_markdown_semantic(text: str, source: str = "<memory>") -> InstructionPlan:
    """Parse Markdown into an :class:`InstructionPlan`.

    The parser tracks fenced code blocks, headings, list runs, table runs, and
    blockquotes. Lines inside a shell block are kept as a single SHELL block
    with per-line hints recorded separately in the plan.
    """
    plan = InstructionPlan(source=source)
    lines = text.splitlines()
    i = 0
    heading = ""

    while i < len(lines):
        raw = lines[i]
        stripped = raw.strip()

        # Fenced code block
        fence = _FENCE_RE.match(raw)
        if fence:
            lang = fence.group(1).lower()
            start = i + 1
            body: list[str] = []
            i += 1
            while i < len(lines) and not _FENCE_RE.match(lines[i]):
                body.append(lines[i])
                i += 1
            i += 1  # skip closing fence
            kind = BlockKind.SHELL if lang in _SHELL_LANGS else BlockKind.CODE
            body_text = "\n".join(body)
            plan.blocks.append(
                Block(
                    kind=kind,
                    text=body_text,
                    line=start,
                    lang=lang,
                    heading=heading,
                    suggested_action=_suggest(kind, body_text, lang),
                )
            )
            if kind == BlockKind.SHELL:
                for bl in body:
                    s = bl.strip()
                    if not s or s.startswith("#"):
                        continue
                    if s.startswith("$ "):
                        s = s[2:].strip()
                    if _PLACEHOLDER_RE.search(s):
                        plan.placeholder_hints.append(s)
                    else:
                        plan.executable_hints.append(s)
            continue

        # Heading
        hmatch = _HEADING_RE.match(raw)
        if hmatch:
            heading = hmatch.group(2).strip()
            plan.headings.append(heading)
            plan.blocks.append(
                Block(
                    kind=BlockKind.HEADING,
                    text=heading,
                    line=i + 1,
                    lang=str(len(hmatch.group(1))),  # heading depth
                    heading=heading,
                    suggested_action=_suggest(BlockKind.HEADING, heading, ""),
                )
            )
            i += 1
            continue

        # Table run (lines starting with |)
        if stripped.startswith("|"):
            start = i + 1
            rows: list[str] = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(lines[i].strip())
                i += 1
            body = "\n".join(rows)
            plan.blocks.append(
                Block(
                    kind=BlockKind.TABLE,
                    text=body,
                    line=start,
                    heading=heading,
                    suggested_action=_suggest(BlockKind.TABLE, body, ""),
                )
            )
            continue

        # List run
        if re.match(r"^\s*([-*+]|\d+\.)\s+", raw):
            start = i + 1
            items: list[str] = []
            while i < len(lines) and re.match(r"^\s*([-*+]|\d+\.)\s+", lines[i]):
                items.append(lines[i].strip())
                i += 1
            body = "\n".join(items)
            plan.blocks.append(
                Block(
                    kind=BlockKind.LIST,
                    text=body,
                    line=start,
                    heading=heading,
                    suggested_action=_suggest(BlockKind.LIST, body, ""),
                )
            )
            continue

        # Blockquote
        if stripped.startswith(">"):
            start = i + 1
            quotes: list[str] = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                quotes.append(lines[i].strip().lstrip(">").strip())
                i += 1
            body = "\n".join(quotes)
            plan.blocks.append(
                Block(
                    kind=BlockKind.QUOTE,
                    text=body,
                    line=start,
                    heading=heading,
                    suggested_action=_suggest(BlockKind.QUOTE, body, ""),
                )
            )
            continue

        # Blank line: skip
        if not stripped:
            i += 1
            continue

        # Prose: gather consecutive non-special lines
        start = i + 1
        prose: list[str] = []
        while i < len(lines):
            cur = lines[i].strip()
            if not cur:
                break
            if _FENCE_RE.match(lines[i]) or _HEADING_RE.match(lines[i]):
                break
            if cur.startswith("|") or cur.startswith(">"):
                break
            if re.match(r"^\s*([-*+]|\d+\.)\s+", lines[i]):
                break
            prose.append(cur)
            i += 1
        if prose:
            body = "\n".join(prose)
            plan.blocks.append(
                Block(
                    kind=BlockKind.PROSE,
                    text=body,
                    line=start,
                    heading=heading,
                    suggested_action=_suggest(BlockKind.PROSE, body, ""),
                )
            )

    return plan


def plan_from_file(path: Path | str) -> InstructionPlan:
    """Read a Markdown file and return its semantic instruction plan."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Markdown file not found: {path}")
    return parse_markdown_semantic(path.read_text(encoding="utf-8"), source=str(path))
