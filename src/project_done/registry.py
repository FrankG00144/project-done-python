"""Load the generated content modules into typed domain objects."""

from __future__ import annotations

from .content import project_exec, project_log, project_retro
from .model import Document, Registry, Section, Skill, SkillName

_MODULES = {
    SkillName.EXEC: project_exec,
    SkillName.LOG: project_log,
    SkillName.RETRO: project_retro,
}


def _to_document(data: dict) -> Document:
    return Document(
        rel=data["rel"],
        raw=data["raw"],
        frontmatter=dict(data["frontmatter"]),
        sections=[Section(**section) for section in data["sections"]],
    )


def build_registry() -> Registry:
    """Build a fresh registry from the verbatim transcribed Markdown."""
    registry = Registry()
    for name, module in _MODULES.items():
        documents = [_to_document(data) for data in module.DOCUMENTS]
        registry.skills[name] = Skill(name=name, documents=documents)
    return registry


# A single shared instance; the source data is immutable in practice.
REGISTRY = build_registry()
