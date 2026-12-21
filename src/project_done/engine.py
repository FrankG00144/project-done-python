"""Query engine over the Project Done rulebook.

This module turns the prose rules into queryable structures. Every literal
string below is copied verbatim from the original Markdown; the docstrings
and module references record where each structure came from. The engine does
not add new policy — it only makes the existing policy addressable from
Python.
"""

from __future__ import annotations

from .model import (
    Decision,
    PermissionAction,
    PermissionGate,
    Registry,
    RiskLevel,
    RiskProfile,
    Role,
    SkillName,
    StoppingPoint,
    Transition,
    VerificationLevel,
    VerificationTier,
)
from .registry import REGISTRY

# ---------------------------------------------------------------------------
# Risk tiers — verbatim from planning.md, "Scale the plan to risk" table.
# ---------------------------------------------------------------------------
RISK_PROFILES: tuple[RiskProfile, ...] = (
    RiskProfile(
        level=RiskLevel.LOW,
        example="Low, such as a wording change in one view",
        plan_and_acceptance=(
            "One sentence can cover the entry point, scope, and visible outcome. "
            "Once approved and authorized, perform necessary checks and self-review. "
            "Usually skip delegation, a separate worktree, and project records."
        ),
    ),
    RiskProfile(
        level=RiskLevel.MEDIUM,
        example="Medium, such as an API field or new query",
        plan_and_acceptance=(
            "Check callers and data sources. List compatibility, failure, boundary, "
            "performance, and regression scenarios. Arrange review based on impact."
        ),
    ),
    RiskProfile(
        level=RiskLevel.HIGH,
        example="High, such as core writes or cross-service transactions",
        plan_and_acceptance=(
            "Trace all relevant paths before implementation. Define failure boundaries, "
            "recovery, independent review, and requirements for real performance, "
            "reliability, and integration checks."
        ),
    ),
)

# ---------------------------------------------------------------------------
# Verification tiers — verbatim from verification.md, "Report each level".
# ---------------------------------------------------------------------------
VERIFICATION_TIERS: tuple[VerificationTier, ...] = (
    VerificationTier(
        level=VerificationLevel.STATIC_AND_COMPILE,
        evidence="Report the target and result of each. Compilation alone cannot prove that tests ran.",
    ),
    VerificationTier(
        level=VerificationLevel.ACTUAL_TESTS,
        evidence=(
            "Check entry point, selection filters, and reports. Distinguish targeted passes, "
            "failures, skips, zero tests, and tests never run. Command success and "
            "self-assessment alone cannot establish coverage."
        ),
    ),
    VerificationTier(
        level=VerificationLevel.MOCK_REPLAY,
        evidence=(
            "State which dependencies were replaced, where the inputs came from, and which "
            "real outcomes remain unproven."
        ),
    ),
    VerificationTier(
        level=VerificationLevel.LIVE_INTEGRATION,
        evidence=(
            "Report database, RPC, message queue, browser, and end-to-end coverage separately. "
            "Verify deployed versions, request and data ownership, and actual state after "
            "failure, rollback, retry, and recovery."
        ),
    ),
    VerificationTier(
        level=VerificationLevel.PERF_RELIABILITY,
        evidence=(
            "Use evidence at the relevant data scale and load, including call counts, duration, "
            "errors, and recovery. Estimates, a single demonstration, and offline runs cannot "
            "establish production behavior."
        ),
    ),
)

# ---------------------------------------------------------------------------
# Permission gates — verbatim from SKILL.md line 17 and workspace.md.
# Each action is authorized separately; carrying one permission never implies
# another.
# ---------------------------------------------------------------------------
PERMISSION_GATES: tuple[PermissionGate, ...] = (
    PermissionGate(PermissionAction.EDIT, "Require explicit permission to delete files, modules, or fields", "SKILL.md"),
    PermissionGate(PermissionAction.DELETE_FILE, "Require explicit permission to delete files, modules, or fields", "SKILL.md"),
    PermissionGate(PermissionAction.MIGRATION, "Require explicit permission to ... run migrations", "SKILL.md"),
    PermissionGate(PermissionAction.DEPENDENCY_UPGRADE, "Require explicit permission to ... upgrade dependencies", "SKILL.md"),
    PermissionGate(PermissionAction.AUTH_PERMISSION_CHANGE, "Require explicit permission to ... change authentication, permissions", "SKILL.md"),
    PermissionGate(PermissionAction.ENV_CONFIG_CHANGE, "Require explicit permission to ... change environment configuration", "SKILL.md"),
    PermissionGate(PermissionAction.GIT_STAGE, "Check permission separately for each Git step", "SKILL.md"),
    PermissionGate(PermissionAction.GIT_COMMIT, "Check permission separately for each Git step", "SKILL.md"),
    PermissionGate(PermissionAction.GIT_MERGE, "Check permission separately for each Git step", "SKILL.md"),
    PermissionGate(PermissionAction.GIT_CHERRY_PICK, "Check permission separately for each Git step", "SKILL.md"),
    PermissionGate(PermissionAction.GIT_SQUASH, "Check permission separately for each Git step", "SKILL.md"),
    PermissionGate(PermissionAction.GIT_PUSH, "Check permission separately for each Git step", "SKILL.md"),
    PermissionGate(PermissionAction.DB_READ, "Check permission separately for each ... database operation", "SKILL.md"),
    PermissionGate(PermissionAction.DB_WRITE, "Check permission separately for each ... database operation", "SKILL.md"),
    PermissionGate(PermissionAction.EXTERNAL_ACTION, "Check permission separately for each ... external action", "SKILL.md"),
    PermissionGate(PermissionAction.RELEASE, "Check permission separately for each ... release", "SKILL.md"),
    PermissionGate(PermissionAction.RECORD_KEEPING, "Check permissions separately for ... saving, ongoing maintenance", "SKILL.md"),
    PermissionGate(PermissionAction.RETROSPECTIVE, "Check permissions separately for retrospectives, walkthroughs, saving", "SKILL.md"),
    PermissionGate(PermissionAction.WORKTREE_CLEANUP, "Cleanup requires separate explicit permission", "workspace.md"),
    PermissionGate(PermissionAction.BACKGROUND_TASK, "Never change rules or schedule background tasks on your own", "SKILL.md"),
)

# The plan/implementation gate from SKILL.md line 15 and planning.md.
PLAN_GATE = (
    "Agree on a plan before implementation, even for one line. ... Confirm both approval "
    "of the specific plan and explicit permission to implement it."
)
READ_ONLY_RULE = (
    "An explicit read-only, no-save, or no-file-change instruction prohibits all writes, "
    "including logs, archives, temporary files, checks that write, and external changes."
)

# ---------------------------------------------------------------------------
# Workflow — the README "How it works" flowchart, as nodes and edges.
# ---------------------------------------------------------------------------
WORKFLOW_NODES: tuple[str, ...] = (
    "You describe the task",
    "Exec checks the code and proposes acceptance cases",
    "Approve the plan and authorize the work?",
    "Implement, test and self-review",
    "Independent review when needed and available",
    "Lead checks the final changes and evidence",
    "You review the diff and decide what ships",
    "Retro explains the code and extracts lessons",
    "Log (decisions / results / resume)",
)

WORKFLOW_TRANSITIONS: tuple[Transition, ...] = (
    Transition("You describe the task", "Exec checks the code and proposes acceptance cases"),
    Transition("Exec checks the code and proposes acceptance cases", "Approve the plan and authorize the work?"),
    Transition("Approve the plan and authorize the work?", "Exec checks the code and proposes acceptance cases", "Revise"),
    Transition("Approve the plan and authorize the work?", "Implement, test and self-review", "Yes"),
    Transition("Implement, test and self-review", "Independent review when needed and available"),
    Transition("Independent review when needed and available", "Implement, test and self-review", "Issues found"),
    Transition("Independent review when needed and available", "Lead checks the final changes and evidence"),
    Transition("Lead checks the final changes and evidence", "You review the diff and decide what ships"),
    Transition("Exec checks the code and proposes acceptance cases", "Log (decisions / results / resume)", "Decisions"),
    Transition("Lead checks the final changes and evidence", "Log (decisions / results / resume)", "Results and gaps"),
    Transition("Log (decisions / results / resume)", "Exec checks the code and proposes acceptance cases", "Resume in a new session"),
    Transition("You review the diff and decide what ships", "Retro explains the code and extracts lessons", "On request"),
)

# Roles — verbatim role names from collaboration.md.
ROLE_DEFINITIONS: dict[Role, str] = {
    Role.OVERALL_LEAD: (
        "breaks down requirements, checks dependencies, assigns workspaces and write access, "
        "and coordinates shared contracts, conflicts, integration across workstreams, final review, and delivery."
    ),
    Role.WORKSTREAM_LEAD: (
        "preserves the original request and user decisions, investigates, designs, sets acceptance "
        "criteria, assigns implementation, reviews the complete workstream, and hands it off to the overall lead."
    ),
    Role.IMPLEMENTATION_AGENT: (
        "checks the basis of the plan, implements, tests, self-reviews, and fixes defects."
    ),
    Role.INDEPENDENT_REVIEWER: (
        "examines the design, actual diff, and evidence in read-only mode by default. "
        "Simulating roles cannot provide independent review."
    ),
    Role.DEVELOPER: "owns the service contract and is the only writer in the code workspace (example).",
}

# Stopping points, ordered from least to most authority.
STOPPING_POINTS: tuple[StoppingPoint, ...] = (
    StoppingPoint.INVESTIGATION,
    StoppingPoint.PLAN_APPROVAL,
    StoppingPoint.IMPLEMENTATION,
    StoppingPoint.SELF_REVIEW,
    StoppingPoint.INDEPENDENT_REVIEW,
    StoppingPoint.HUMAN_REVIEW,
    StoppingPoint.INTEGRATION,
)


class ProjectDoneEngine:
    """Queryable facade over the original rulebook."""

    def __init__(self, registry: Registry | None = None) -> None:
        self.registry = registry or REGISTRY

    # -- skills ------------------------------------------------------------
    def skills(self) -> list:
        return [self.registry.get(name) for name in SkillName]

    def skill(self, name: SkillName | str) -> object:
        return self.registry.get(name)

    def documents(self, name: SkillName | str) -> list:
        return list(self.registry.get(name).documents)

    def rules(self, name: SkillName | str, section_title: str | None = None) -> list[str]:
        """Return bullet rules across all documents, optionally one section."""
        skill = self.registry.get(name)
        found: list[str] = []
        for doc in skill.documents:
            for section in doc.sections:
                if section_title and section.title != section_title:
                    continue
                found.extend(section.rules)
        return found

    # -- structured policy -------------------------------------------------
    def risk_profile(self, level: RiskLevel | str) -> RiskProfile:
        level = RiskLevel(level)
        return next(p for p in RISK_PROFILES if p.level == level)

    def verification_tier(self, level: VerificationLevel | str) -> VerificationTier:
        level = VerificationLevel(level)
        return next(t for t in VERIFICATION_TIERS if t.level == level)

    def gate(self, action: PermissionAction | str) -> PermissionGate:
        action = PermissionAction(action)
        return next(g for g in PERMISSION_GATES if g.action == action)

    def workflow_edges(self) -> list[Transition]:
        return list(WORKFLOW_TRANSITIONS)

    def next_stage(self, stage: str) -> list[str]:
        return [t.target for t in WORKFLOW_TRANSITIONS if t.source == stage]

    def stopping_point_index(self, point: StoppingPoint | str) -> int:
        point = StoppingPoint(point)
        return STOPPING_POINTS.index(point)

    # -- decision ----------------------------------------------------------
    def decide(
        self,
        action: PermissionAction | str,
        granted: set[PermissionAction] | set[str] | None = None,
        read_only: bool = False,
    ) -> Decision:
        """Check a proposed action against the rulebook.

        ``granted`` is the set of explicitly authorized actions. Read-only
        mode overrides everything: no action is permitted.
        """
        action = PermissionAction(action)
        gate = self.gate(action)
        if read_only:
            return Decision(action, False, READ_ONLY_RULE, True)
        granted_enums = {PermissionAction(g) for g in (granted or set())}
        allowed = action in granted_enums
        reason = (
            f"Allowed: explicit permission present for '{action.value}'."
            if allowed
            else f"Blocked: '{gate.rule}' ({gate.source})."
        )
        return Decision(action, allowed, reason, True)

    def plan_status(self, plan_approved: bool, implement_permission: bool) -> str:
        """Encode the two-key gate: plan approval AND implementation permission."""
        if plan_approved and implement_permission:
            return "Proceed: plan approved and implementation authorized."
        if plan_approved:
            return "Hold: plan approved, but implementation not authorized."
        return "Hold: plan not approved."


ENGINE = ProjectDoneEngine()
