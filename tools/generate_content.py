#!/usr/bin/env python3
"""Transcribe the original Markdown skills into Python content modules.

The original repository is treated as read-only. This script reads every
Markdown file under ``skills/`` and emits one generated module per skill into
``src/project_done/content/``.

Each emitted module keeps the EXACT original Markdown text in the ``raw``
field. That raw text is the single source of truth used by the
semantic-equivalence tests, so the Python port cannot silently drift from the
original rulebook. A parsed structure (frontmatter + sections) is emitted
alongside it so the rules can be queried programmatically.
"""

from __future__ import annotations

import argparse
import pprint
import re
from pathlib import Path

SKILLS = ("project-exec", "project-log", "project-retro")

FRONTMATTER_RE = re.compile(r"\A---\n(.*?)\n---\n?", re.S)
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*$")


def parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    """Return (frontmatter, body) — body has the frontmatter block removed."""
    match = FRONTMATTER_RE.match(text)
    if not match:
        return {}, text
    fields: dict[str, str] = {}
    for line in match.group(1).splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            fields[key.strip()] = value.strip()
    return fields, text[match.end():]


def parse_sections(text: str) -> list[dict[str, object]]:
    """Split a Markdown body into heading-delimited sections."""
    sections: list[dict[str, object]] = []
    current: dict[str, object] | None = None
    for line in text.splitlines():
        match = HEADING_RE.match(line)
        if match:
            current = {
                "level": len(match.group(1)),
                "title": match.group(2),
                "body": [],
            }
            sections.append(current)
        elif current is not None:
            current["body"].append(line)  # type: ignore[union-attr]
    for section in sections:
        section["body"] = "\n".join(section["body"]).strip("\n")  # type: ignore[arg-type]
    return sections


def collect_documents(source_skills: Path) -> list[dict[str, object]]:
    """Read every Markdown file of one skill, preserving raw text verbatim."""
    documents: list[dict[str, object]] = []
    for path in sorted(source_skills.rglob("*.md")):
        raw = path.read_text(encoding="utf-8")
        frontmatter, body = parse_frontmatter(raw)
        documents.append(
            {
                "rel": path.relative_to(source_skills).as_posix(),
                "raw": raw,
                "frontmatter": frontmatter,
                "sections": parse_sections(body if frontmatter else raw),
            }
        )
    return documents


def emit_module(skill: str, documents: list[dict[str, object]], out_dir: Path) -> Path:
    """Write one generated Python module for a skill."""
    rendered = pprint.pformat(documents, width=100, sort_dicts=False)
    module = f'''"""GENERATED FILE — do not edit by hand.

Regenerate with: python tools/generate_content.py

Verbatim transcription of the original ``{skill}`` skill. The ``raw``
field is the exact original Markdown text and is the source of truth for
all semantic-equivalence checks.
"""

DOCUMENTS = {rendered}
'''
    target = out_dir / f"{skill.replace('-', '_')}.py"
    target.write_text(module, encoding="utf-8")
    return target


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=Path("../project-done-inspect/skills"))
    parser.add_argument("--out", type=Path, default=Path("src/project_done/content"))
    args = parser.parse_args()

    source = args.source.resolve()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)

    if not source.exists():
        raise SystemExit(f"Source skills directory not found: {source}")

    for skill in SKILLS:
        skill_dir = source / skill
        if not skill_dir.exists():
            raise SystemExit(f"Skill directory not found: {skill_dir}")
        documents = collect_documents(skill_dir)
        target = emit_module(skill, documents, out)
        print(f"{skill}: {len(documents)} documents -> {target}")


if __name__ == "__main__":
    main()
