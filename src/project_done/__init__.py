"""Project Done — agent-agnostic Python port of the rulebook.

The original project ships three Codex skills as Markdown instructions. This
package keeps every rule verbatim as Python data and exposes a query engine
and CLI over it. It does not depend on Codex skill discovery and can be used
from Codex, Claude Code, Cursor, or any agent that can run a shell or import
Python. The source repository is never modified.

Quick start::

    from project_done import ENGINE, SkillName
    ENGINE.skill(SkillName.EXEC).description
    ENGINE.risk_profile("high").plan_and_acceptance
"""

from .engine import (
    ENGINE,
    PERMISSION_GATES,
    RISK_PROFILES,
    VERIFICATION_TIERS,
    WORKFLOW_NODES,
    WORKFLOW_TRANSITIONS,
    ProjectDoneEngine,
)
from .model import (
    Decision,
    Document,
    PermissionAction,
    PermissionGate,
    Registry,
    RiskLevel,
    RiskProfile,
    Role,
    Section,
    Skill,
    SkillName,
    StoppingPoint,
    Transition,
    VerificationLevel,
    VerificationTier,
)
from .registry import REGISTRY, build_registry
from .renderer import render_document, render_registry, render_skill, skill_outline
from .md_runner import (
    Command,
    ParsedBlock,
    RunResult,
    collect_commands,
    dry_run,
    format_results,
    list_commands,
    parse_markdown,
    run_commands,
    run_markdown_file,
)
from .md_agent import (
    Block,
    BlockKind,
    InstructionPlan,
    parse_markdown_semantic,
    plan_from_file,
)
from .goldenset import (
    GOLDEN_CASES,
    CaseResult,
    GoldenCase,
    all_golden_pass,
    evaluate_case,
    golden_set_report,
    run_golden_set,
)
from .agent_adapter import (
    AgentAdapter,
    AgentCaseResult,
    AgentObservation,
    AgentRequest,
    CommandAgentAdapter,
    E2EExpectation,
    RuleEngineAdapter,
    agent_golden_report,
    all_agent_golden_pass,
    evaluate_agent_case,
    observation_from_output,
    run_agent_golden_set,
)

__version__ = "1.0.0"
__all__ = [
    "ENGINE",
    "REGISTRY",
    "RISK_PROFILES",
    "VERIFICATION_TIERS",
    "PERMISSION_GATES",
    "WORKFLOW_NODES",
    "WORKFLOW_TRANSITIONS",
    "ProjectDoneEngine",
    "Decision",
    "Document",
    "PermissionAction",
    "PermissionGate",
    "Registry",
    "RiskLevel",
    "RiskProfile",
    "Role",
    "Section",
    "Skill",
    "SkillName",
    "StoppingPoint",
    "Transition",
    "VerificationLevel",
    "VerificationTier",
    "build_registry",
    "render_document",
    "render_registry",
    "render_skill",
    "skill_outline",
    "Command",
    "ParsedBlock",
    "RunResult",
    "collect_commands",
    "dry_run",
    "format_results",
    "list_commands",
    "parse_markdown",
    "run_commands",
    "run_markdown_file",
    "Block",
    "BlockKind",
    "InstructionPlan",
    "parse_markdown_semantic",
    "plan_from_file",
    "GOLDEN_CASES",
    "CaseResult",
    "GoldenCase",
    "all_golden_pass",
    "evaluate_case",
    "golden_set_report",
    "run_golden_set",
    "AgentAdapter",
    "AgentCaseResult",
    "AgentObservation",
    "AgentRequest",
    "CommandAgentAdapter",
    "E2EExpectation",
    "RuleEngineAdapter",
    "agent_golden_report",
    "all_agent_golden_pass",
    "evaluate_agent_case",
    "observation_from_output",
    "run_agent_golden_set",
    "__version__",
]
