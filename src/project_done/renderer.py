"""Render the structured rulebook back to Markdown and to a compact outline.

The renderer reads only the verbatim ``raw`` field of each document, so it can
be used to reconstruct the original skill files byte-for-byte (proving the
Python port did not lose any rule text).
"""

from __future__ import annotations

from .model import Document, Registry, Skill


def render_document(document: Document) -> str:
    """Return the exact original Markdown of a document."""
    return document.raw


def render_skill(skill: Skill) -> dict[str, str]:
    """Return {relative path: original Markdown} for every document in a skill."""
    return {doc.rel: doc.raw for doc in skill.documents}


def render_registry(registry: Registry) -> dict[str, dict[str, str]]:
    """Return the whole rulebook as {skill: {path: original Markdown}}."""
    return {
        skill.name.value: render_skill(skill)
        for skill in registry.skills.values()
    }


def outline(document: Document) -> list[str]:
    """Return a Markdown outline of one document (heading tree)."""
    lines: list[str] = []
    for section in document.sections:
        lines.append("  " * (section.level - 1) + f"- {section.title}")
    return lines


def skill_outline(skill: Skill) -> str:
    """Return a printable outline of a whole skill."""
    out: list[str] = [f"# {skill.name.value}"]
    for doc in skill.documents:
        out.append(f"\n## {doc.rel}")
        out.extend(outline(doc))
    return "\n".join(out)
