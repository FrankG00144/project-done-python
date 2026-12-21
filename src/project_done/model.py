"""Domain model for the Project Done Python port.

The original project is a set of Markdown instruction files (agent skills).
This module gives those instructions a typed Python representation. Nothing
is re-interpreted: the enums and dataclasses below mirror the vocabulary that
already appears in the source Markdown, and every rule keeps a reference to
the document it came from.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from enum import Enum

_BULLET_RE = re.compile(r"^\s*-\s+(.*)$")
_NUMBERED_RE = re.compile(r"^\s*\d+\.\s+(.*)$")


class SkillName(str, Enum):
    """The three skills shipped by the project."""

    EXEC = "project-exec"
    LOG = "project-log"
    RETRO = "project-retro"


class RiskLevel(str, Enum):
    """Risk tiers from ``planning.md`` -> "Scale the plan to risk"."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class Role(str, Enum):
    """Roles from ``collaboration.md`` -> "Assign responsibilities"."""

    OVERALL_LEAD = "overall lead"
    WORKSTREAM_LEAD = "workstream lead"
    IMPLEMENTATION_AGENT = "implementation agent"
    INDEPENDENT_REVIEWER = "independent reviewer"
    DEVELOPER = "developer"


class VerificationLevel(str, Enum):
    """Reporting levels from ``verification.md`` -> "Report each level separately"."""

    STATIC_AND_COMPILE = "static checks / source compilation / test compilation"
    ACTUAL_TESTS = "actual tests"
    MOCK_REPLAY = "mocks, simulations, or replay"
    LIVE_INTEGRATION = "live integration"
    PERF_RELIABILITY = "performance and reliability"


class PermissionAction(str, Enum):
    """Actions that the source rules require to be authorized separately.

    Taken from ``SKILL.md`` line 17 and ``workspace.md`` -> "Check each
    operation separately".
    """

    EDIT = "edit"
    DELETE_FILE = "delete files / modules / fields"
    MIGRATION = "run migrations"
    DEPENDENCY_UPGRADE = "upgrade dependencies"
    AUTH_PERMISSION_CHANGE = "change authentication / permissions"
    ENV_CONFIG_CHANGE = "change environment configuration"
    GIT_STAGE = "git stage"
    GIT_COMMIT = "git commit"
    GIT_MERGE = "git merge"
    GIT_CHERRY_PICK = "git cherry-pick"
    GIT_SQUASH = "git squash merge"
    GIT_PUSH = "git push"
    DB_READ = "database read"
    DB_WRITE = "database write"
    EXTERNAL_ACTION = "external action"
    RELEASE = "release / deploy"
    RECORD_KEEPING = "project record maintenance"
    RETROSPECTIVE = "retrospective / walkthrough saving"
    WORKTREE_CLEANUP = "worktree cleanup"
    BACKGROUND_TASK = "schedule background task / change rules"


class StoppingPoint(str, Enum):
    """The agreed stopping points a task can be handed off at."""

    INVESTIGATION = "investigation / proposal (chat only)"
    PLAN_APPROVAL = "plan approved, implementation held"
    IMPLEMENTATION = "implementation through local tests"
    SELF_REVIEW = "developer self-review"
    INDEPENDENT_REVIEW = "independent review"
    HUMAN_REVIEW = "handoff for human review"
    INTEGRATION = "integration / release"


@dataclass(frozen=True)
class Section:
    """One heading-delimited section of a Markdown document."""

    level: int
    title: str
    body: str

    @property
    def rules(self) -> list[str]:
        """List items inside this section (the individual rules).

        The source mixes ``- `` bullets with ``1. `` numbered steps, so both
        forms are recognized.
        """
        found: list[str] = []
        for line in self.body.splitlines():
            match = _BULLET_RE.match(line) or _NUMBERED_RE.match(line)
            if match:
                found.append(match.group(1).strip())
        return found


@dataclass(frozen=True)
class Document:
    """A verbatim Markdown document, parsed into sections."""

    rel: str
    raw: str
    frontmatter: dict[str, str]
    sections: list[Section]

    @property
    def name(self) -> str:
        return self.rel

    @property
    def is_entry_point(self) -> bool:
        return self.rel == "SKILL.md"


@dataclass(frozen=True)
class Skill:
    """A complete skill: its entry point plus linked references."""

    name: SkillName
    documents: list[Document]

    @property
    def entry_point(self) -> Document:
        for doc in self.documents:
            if doc.is_entry_point:
                return doc
        raise KeyError(f"{self.name.value} has no SKILL.md entry point")

    @property
    def description(self) -> str:
        return self.entry_point.frontmatter.get("description", "")

    @property
    def references(self) -> list[Document]:
        return [doc for doc in self.documents if not doc.is_entry_point]

    def document(self, rel: str) -> Document:
        for doc in self.documents:
            if doc.rel == rel:
                return doc
        raise KeyError(f"No document {rel!r} in {self.name.value}")


@dataclass(frozen=True)
class RiskProfile:
    """A row of the risk table in ``planning.md``."""

    level: RiskLevel
    example: str
    plan_and_acceptance: str


@dataclass(frozen=True)
class VerificationTier:
    """A row of the verification table in ``verification.md``."""

    level: VerificationLevel
    evidence: str


@dataclass(frozen=True)
class PermissionGate:
    """A single action that requires its own explicit permission."""

    action: PermissionAction
    rule: str
    source: str


@dataclass(frozen=True)
class Transition:
    """An edge of the workflow graph from the README flowchart."""

    source: str
    target: str
    label: str = ""


@dataclass
class Decision:
    """Result of checking a proposed action against the rulebook."""

    action: PermissionAction
    allowed: bool
    reason: str
    requires_explicit_permission: bool = True


@dataclass
class Registry:
    """All parsed skills, built from the generated content modules."""

    skills: dict[SkillName, Skill] = field(default_factory=dict)

    def get(self, name: SkillName | str) -> Skill:
        if isinstance(name, str):
            name = SkillName(name)
        return self.skills[name]

    def all_documents(self) -> list[Document]:
        return [doc for skill in self.skills.values() for doc in skill.documents]
