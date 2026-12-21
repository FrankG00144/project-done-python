"""Tests for the semantic Markdown parser (agent-instruction mode)."""

from __future__ import annotations

import json
from pathlib import Path

from project_done.md_agent import (
    BlockKind,
    parse_markdown_semantic,
    plan_from_file,
)

DOC = """# Title

Intro prose here.

## Commands

```bash
# comment
echo hi
echo <TODO>
```

## Data

| A | B |
| --- | --- |
| 1 | 2 |

- first item
- second item

> quoted text
"""


def test_block_kinds():
    plan = parse_markdown_semantic(DOC)
    kinds = {b.kind for b in plan.blocks}
    assert BlockKind.PROSE in kinds
    assert BlockKind.HEADING in kinds
    assert BlockKind.SHELL in kinds
    assert BlockKind.TABLE in kinds
    assert BlockKind.LIST in kinds
    assert BlockKind.QUOTE in kinds


def test_headings_captured():
    plan = parse_markdown_semantic(DOC)
    assert plan.headings == ["Title", "Commands", "Data"]


def test_hints_separate_commands_and_placeholders():
    plan = parse_markdown_semantic(DOC)
    assert plan.executable_hints == ["echo hi"]
    assert plan.placeholder_hints == ["echo <TODO>"]


def test_json_roundtrip():
    plan = parse_markdown_semantic(DOC)
    data = json.loads(plan.to_json())
    assert data["source"] == "<memory>"
    assert data["summary"].startswith(str(len(plan.blocks)))
    assert any(b["kind"] == "table" for b in data["blocks"])


def test_non_shell_code_is_code():
    doc = "```python\nprint('x')\n```\n"
    plan = parse_markdown_semantic(doc)
    assert plan.blocks[0].kind == BlockKind.CODE
    assert plan.executable_hints == []


def test_plan_from_file(tmp_path: Path):
    path = tmp_path / "doc.md"
    path.write_text(DOC, encoding="utf-8")
    plan = plan_from_file(path)
    assert plan.source == str(path)
    assert len(plan.headings) == 3


def test_plan_from_missing_file(tmp_path: Path):
    try:
        plan_from_file(tmp_path / "missing.md")
    except FileNotFoundError:
        pass
    else:
        raise AssertionError("expected FileNotFoundError")


def test_render_is_readable():
    plan = parse_markdown_semantic(DOC)
    rendered = plan.render()
    assert "Instruction plan" in rendered
    assert "echo hi" in rendered
