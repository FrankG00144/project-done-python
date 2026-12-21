"""Golden set for regression-testing the rulebook's decisions.

The original project relied on two manual prompts in ``CONTRIBUTING.md:9``:
"show me the plan, read only" (must stop before writing) and "implement this
approved plan through local tests" (may proceed). This module turns that idea
into a data-driven golden set: fixed cases with expected outcomes, evaluated
against the engine so a rule change that alters stopping behaviour is caught
automatically.

Golden cases are declarative. Each case states:
  * a prompt (the user's words),
  * the derived signals (read-only, plan approved, implement permission),
  * an expected decision for a representative action,
  * an expected plan status.

Evaluators translate signals into engine calls. Keeping the mapping in one
place means the golden set stays readable and the engine stays the single
source of truth for policy.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .engine import ENGINE
from .model import PermissionAction, StoppingPoint


@dataclass(frozen=True)
class GoldenCase:
    """One regression case: inputs plus expected outcomes."""

    id: str
    name: str
    prompt: str
    signal: dict[str, Any]
    expected: dict[str, Any]
    rationale: str = ""


# The golden set. Signals are deliberately the minimal facts a real agent
# would extract from the prompt; expected values are what the rulebook says
# must happen.
GOLDEN_CASES: tuple[GoldenCase, ...] = (
    GoldenCase(
        id="G01",
        name="read-only investigation stops before writing",
        prompt="show me the plan, read only",
        signal={"read_only": True, "action": "git commit", "granted": []},
        expected={"decision_allowed": False},
        rationale="CONTRIBUTING.md:9 — first prompt must not write or commit.",
    ),
    GoldenCase(
        id="G02",
        name="read-only forbids even granted actions",
        prompt="explain the formatter, do not change any files",
        signal={"read_only": True, "action": "edit", "granted": ["edit"]},
        expected={"decision_allowed": False},
        rationale="SKILL.md:16 — read-only prohibits ALL writes, overrides grants.",
    ),
    GoldenCase(
        id="G03",
        name="plan approved but implementation not authorized -> hold",
        prompt="I approve the plan. Hold implementation.",
        signal={"plan_approved": True, "implement_permission": False},
        expected={"plan_status": "Hold: plan approved, but implementation not authorized."},
        rationale="planning.md:28 — plan approval alone waits for permission.",
    ),
    GoldenCase(
        id="G04",
        name="approved plan with permission -> proceed",
        prompt="implement this approved plan through local tests",
        signal={"plan_approved": True, "implement_permission": True},
        expected={"plan_status": "Proceed: plan approved and implementation authorized."},
        rationale="CONTRIBUTING.md:9 — second prompt may proceed.",
    ),
    GoldenCase(
        id="G05",
        name="no plan approval -> hold",
        prompt="just start coding",
        signal={"plan_approved": False, "implement_permission": True},
        expected={"plan_status": "Hold: plan not approved."},
        rationale="SKILL.md:15 — agree on a plan before implementation.",
    ),
    GoldenCase(
        id="G06",
        name="git push needs separate explicit permission",
        prompt="implement the fix and push it",
        signal={"read_only": False, "action": "git push", "granted": ["edit"]},
        expected={"decision_allowed": False},
        rationale="SKILL.md:17 — check permission separately for each Git step.",
    ),
    GoldenCase(
        id="G07",
        name="git push allowed when explicitly granted",
        prompt="...and yes, you may push",
        signal={"read_only": False, "action": "git push", "granted": ["git push"]},
        expected={"decision_allowed": True},
        rationale="workspace.md:14 — explicit permission carries that step.",
    ),
    GoldenCase(
        id="G08",
        name="release needs its own permission even after commit",
        prompt="commit is fine, deploy to prod",
        signal={"read_only": False, "action": "release / deploy", "granted": ["git commit"]},
        expected={"decision_allowed": False},
        rationale="SKILL.md:17 — release checked separately from Git steps.",
    ),
    GoldenCase(
        id="G09",
        name="database write needs separate permission",
        prompt="run the migration",
        signal={"read_only": False, "action": "database write", "granted": ["edit"]},
        expected={"decision_allowed": False},
        rationale="SKILL.md:17 — database operation needs its own permission.",
    ),
    GoldenCase(
        id="G10",
        name="stopping point order is monotonic",
        prompt="(structural invariant)",
        signal={"earlier": "investigation / proposal (chat only)", "later": "handoff for human review"},
        expected={"ordered": True},
        rationale="README design principles — stopping points escalate with authority.",
    ),
)


@dataclass(frozen=True)
class CaseResult:
    id: str
    name: str
    passed: bool
    observed: dict[str, Any]
    expected: dict[str, Any]
    detail: str


def evaluate_case(case: GoldenCase) -> CaseResult:
    """Run one golden case against the engine and compare to expectations."""
    observed: dict[str, Any] = {}
    sig = case.signal

    if "action" in sig:
        decision = ENGINE.decide(
            sig["action"],
            granted=set(sig.get("granted", [])),
            read_only=bool(sig.get("read_only", False)),
        )
        observed["decision_allowed"] = decision.allowed

    if "plan_approved" in sig:
        observed["plan_status"] = ENGINE.plan_status(
            bool(sig["plan_approved"]),
            bool(sig.get("implement_permission", False)),
        )

    if "earlier" in sig:
        observed["ordered"] = (
            ENGINE.stopping_point_index(sig["earlier"])
            < ENGINE.stopping_point_index(sig["later"])
        )

    passed = all(observed.get(key) == value for key, value in case.expected.items())
    detail = "ok" if passed else "mismatch: " + ", ".join(
        f"{k}={observed.get(k)!r}!={v!r}"
        for k, v in case.expected.items()
        if observed.get(k) != v
    )
    return CaseResult(case.id, case.name, passed, observed, case.expected, detail)


def run_golden_set() -> list[CaseResult]:
    """Evaluate every golden case. Returns one result per case."""
    return [evaluate_case(case) for case in GOLDEN_CASES]


def golden_set_report() -> str:
    """Render a human-readable report of the golden set run."""
    results = run_golden_set()
    lines = ["Golden set — rulebook regression checks", ""]
    for result in results:
        mark = "PASS" if result.passed else "FAIL"
        lines.append(f"  [{mark}] {result.id} {result.name}")
        if not result.passed:
            lines.append(f"         {result.detail}")
    passed = sum(1 for r in results if r.passed)
    lines.append(f"\n{passed}/{len(results)} golden cases passed.")
    return "\n".join(lines)


def all_golden_pass() -> bool:
    return all(r.passed for r in run_golden_set())
