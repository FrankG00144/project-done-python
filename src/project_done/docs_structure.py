"""The Markdown documents retained by the Python port.

The original project had two kinds of Markdown:

1. Human-facing documentation (README, guides, examples, meta files). These
   are kept as ordinary Markdown in this package.
2. Agent skill rulebooks (SKILL.md + references/*.md). These are kept
   verbatim as Python data under ``src/project_done/content/`` and can be
   reconstructed with the ``export`` CLI command.

This module lists kind (1) so the ``md-structure`` command can report it.
"""

from __future__ import annotations

# (path, purpose) — mirrors the original repository's human-facing docs.
HUMAN_DOCS: tuple[tuple[str, str], ...] = (
    ("README.md", "Project overview (verbatim from original)"),
    ("README.zh-CN.md", "Project overview, Simplified Chinese"),
    ("docs/en/guide.md", "User guide, English"),
    ("docs/zh-CN/guide.md", "User guide, Simplified Chinese"),
    ("examples/README.md", "Worked examples, English"),
    ("examples/README.zh-CN.md", "Worked examples, Simplified Chinese"),
    ("examples/AGENTS.example.md", "Optional project-preferences example"),
    ("CHANGELOG.md", "Version history"),
    ("CONTRIBUTING.md", "Contribution guide"),
    ("LICENSE", "MIT license (not Markdown, kept for parity)"),
    ("STRUCTURE.md", "Python-port structure and md-retention manifest (added)"),
    ("AGENT.md", "Agent instruction file for md-instruction mode (added)"),
    ("contributing/PULL_REQUEST_TEMPLATE.md", "Upstream PR template (added)"),
)

# Kind (2): rulebooks, kept verbatim as Python data.
RULEBOOK_DOCS: tuple[str, ...] = (
    "skills/project-exec/SKILL.md",
    "skills/project-exec/references/*.md",
    "skills/project-log/SKILL.md",
    "skills/project-log/references/*.md",
    "skills/project-retro/SKILL.md",
    "skills/project-retro/references/*.md",
)
