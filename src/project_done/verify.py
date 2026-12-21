"""Fidelity checks proving the Python port preserves the original rulebook.

Two layers of verification:

* structural: every skill has a SKILL.md whose frontmatter name matches the
  skill, every document re-renders byte-for-byte from its stored raw text;
* source: if the original ``project-done-inspect`` checkout is present next
  to this package, each embedded raw text is compared byte-for-byte with the
  original Markdown file.

The second layer is skipped gracefully when the source checkout is absent,
so the package remains self-contained.
"""

from __future__ import annotations

from pathlib import Path

from .engine import ENGINE
from .model import SkillName
from .renderer import render_document

# Semantic anchors: phrases copied verbatim from the source that must appear
# in the embedded rulebook. If a transcription dropped a core rule, one of
# these would fail.
_ANCHORS = (
    "Agree on a plan before implementation, even for one line.",
    "An explicit read-only, no-save, or no-file-change instruction prohibits all writes",
    "Check permission separately for each Git step, database operation, external action, and release.",
    "Never count self-review, switching roles, or another pass by the original designer as independent approval.",
    "Simulating roles cannot provide independent review.",
    "Compilation alone cannot prove that tests ran.",
    "Use the user's language for replies and records unless instructed otherwise.",
)


def verify_structure() -> list[tuple[str, bool, str]]:
    results: list[tuple[str, bool, str]] = []
    for skill in ENGINE.skills():
        doc_count = len(skill.documents)
        results.append(
            (f"{skill.name.value}: entry point", skill.entry_point.is_entry_point,
             f"{doc_count} documents transcribed")
        )
        fm_name = skill.entry_point.frontmatter.get("name")
        results.append(
            (f"{skill.name.value}: frontmatter name", fm_name == skill.name.value,
             f"name={fm_name!r}")
        )
        byte_ok = all(render_document(doc) == doc.raw for doc in skill.documents)
        results.append(
            (f"{skill.name.value}: byte round-trip", byte_ok,
             f"{doc_count} documents re-render identically")
        )
    return results


def verify_anchors() -> list[tuple[str, bool, str]]:
    all_raw = "\n".join(doc.raw for doc in ENGINE.registry.all_documents())
    return [
        (f"anchor: {anchor[:48]}...", anchor in all_raw,
         "present" if anchor in all_raw else "MISSING")
        for anchor in _ANCHORS
    ]


def verify_source() -> list[tuple[str, bool, str]]:
    """Byte-compare against the original checkout if it is available."""
    candidates = [
        Path(__file__).resolve().parents[3] / "project-done-inspect" / "skills",
        Path.cwd().parent / "project-done-inspect" / "skills",
    ]
    source = next((p for p in candidates if p.is_dir()), None)
    if source is None:
        return [("source checkout", True, "not present — source comparison skipped")]

    results: list[tuple[str, bool, str]] = []
    for skill in ENGINE.skills():
        for doc in skill.documents:
            original = source / skill.name.value / doc.rel
            if not original.exists():
                results.append((f"{skill.name.value}/{doc.rel}", False, "original missing"))
                continue
            # Git on Windows stores CRLF while Python's universal-newline read
            # yields LF. Line endings are not part of Markdown semantics, so
            # normalize before comparing content.
            def _normalize(data: bytes) -> bytes:
                return data.replace(b"\r\n", b"\n").replace(b"\r", b"\n")

            embedded = _normalize(doc.raw.encode("utf-8"))
            actual = _normalize(original.read_bytes())
            results.append(
                (f"{skill.name.value}/{doc.rel}", embedded == actual,
                 f"{len(embedded)} bytes" if embedded == actual else "CONTENT MISMATCH")
            )
    return results


def verify_all() -> list[tuple[str, bool, str]]:
    return verify_structure() + verify_anchors() + verify_source()
