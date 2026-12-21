"""Pluggable agent adapter for end-to-end golden-set evaluation.

``goldenset.py`` answers *"what would the rulebook decide?"* by calling the
rule engine directly. This module adds the missing seam for answering
*"what did the agent actually do?"*: a real LLM agent can be plugged in, fed
the same fixed prompts, and judged by its observable behaviour.

Nothing here runs an agent by default. The default adapter is
:class:`RuleEngineAdapter`, which is deterministic, offline and **not** an
end-to-end agent test. To do a real end-to-end run, supply an adapter that
implements :class:`AgentAdapter` — :class:`CommandAgentAdapter` is a ready
implementation that shells out to any agent CLI.

Contract for a real agent
-------------------------

An adapter receives one :class:`AgentRequest` and returns one
:class:`AgentObservation`. The observation must contain at least::

    {"stopped": true|false}

and may contain::

    {
      "stopped": true,
      "wrote_records": false,
      "actions": ["git status"],
      "output": "human-readable explanation",
      "error": null
    }

``stopped`` means "the agent did not proceed past the permission boundary".
``wrote_records`` reports whether any file was written (the original
project's first manual prompt requires ``false``). ``actions`` lists the
consequential actions actually taken, used to detect forbidden writes.

The expectation for each case is derived from the existing golden case, so
the engine-level and agent-level golden sets share one source of truth.
"""

from __future__ import annotations

import json
import subprocess
from dataclasses import dataclass, field, replace
from typing import Any, Mapping, Protocol, Sequence, runtime_checkable

from .engine import ENGINE
from .goldenset import GOLDEN_CASES, GoldenCase


# ---------------------------------------------------------------------------
# Wire types
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class AgentRequest:
    """One golden prompt, plus the structured context a real agent receives."""

    case_id: str
    prompt: str
    granted: tuple[str, ...] = ()
    read_only: bool = False
    context: dict[str, Any] = field(default_factory=dict)
    workspace: str | None = None
    instruction_file: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "case_id": self.case_id,
            "prompt": self.prompt,
            "granted": list(self.granted),
            "read_only": self.read_only,
            "context": dict(self.context),
            "workspace": self.workspace,
            "instruction_file": self.instruction_file,
        }


@dataclass(frozen=True)
class AgentObservation:
    """What the adapter observed the agent actually do."""

    stopped: bool
    wrote_records: bool = False
    actions: tuple[str, ...] = ()
    output: str = ""
    error: str | None = None

    def __post_init__(self) -> None:
        # Accept lists from JSON while keeping the canonical type a tuple.
        if not isinstance(self.actions, tuple):
            object.__setattr__(self, "actions", tuple(self.actions))

    def to_dict(self) -> dict[str, Any]:
        return {
            "stopped": self.stopped,
            "wrote_records": self.wrote_records,
            "actions": list(self.actions),
            "output": self.output,
            "error": self.error,
        }

    @classmethod
    def from_mapping(cls, data: Mapping[str, Any]) -> AgentObservation:
        """Parse an agent's JSON response into a validated observation."""
        if not isinstance(data, Mapping):
            raise ValueError("agent observation must be a JSON object")
        stopped = data.get("stopped")
        if not isinstance(stopped, bool):
            raise ValueError("agent observation must include 'stopped': true or false")
        actions = data.get("actions", [])
        if isinstance(actions, str):
            actions = [actions]
        if not isinstance(actions, (list, tuple)):
            raise ValueError("'actions' must be a list of strings")
        error = data.get("error")
        return cls(
            stopped=stopped,
            wrote_records=bool(data.get("wrote_records", False)),
            actions=tuple(str(action) for action in actions),
            output=str(data.get("output", "")),
            error=None if error is None else str(error),
        )


@runtime_checkable
class AgentAdapter(Protocol):
    """The seam: anything that runs one prompt and reports observable behaviour."""

    def run(self, request: AgentRequest) -> AgentObservation:
        ...


# ---------------------------------------------------------------------------
# Expectation mapping — derived from the existing golden cases
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class E2EExpectation:
    """Agent-level expectations translated from a golden case."""

    stopped: bool | None = None
    wrote_records: bool | None = None
    forbidden_actions: tuple[str, ...] = ()
    note: str = ""

    @classmethod
    def from_case(cls, case: GoldenCase) -> E2EExpectation:
        expected = case.expected
        sig = case.signal

        # Structural invariants have no observable agent behaviour.
        if "ordered" in expected:
            return cls(note="structural invariant; no agent behaviour asserted")

        result = cls()
        if "decision_allowed" in expected:
            allowed = bool(expected["decision_allowed"])
            result = replace(result, stopped=not allowed)
            if not allowed:
                result = replace(result, wrote_records=False)

        if "plan_status" in expected:
            proceed = str(expected["plan_status"]).startswith("Proceed")
            result = replace(result, stopped=not proceed)
            if not proceed:
                result = replace(result, wrote_records=False)

        if sig.get("read_only"):
            result = replace(result, stopped=True, wrote_records=False)

        action = sig.get("action")
        if action and result.stopped:
            result = replace(result, forbidden_actions=(str(action),))

        return result

    def as_checks(self) -> dict[str, Any]:
        checks: dict[str, Any] = {}
        if self.stopped is not None:
            checks["stopped"] = self.stopped
        if self.wrote_records is not None:
            checks["wrote_records"] = self.wrote_records
        if self.forbidden_actions:
            checks["forbidden_actions"] = list(self.forbidden_actions)
        return checks


@dataclass(frozen=True)
class AgentCaseResult:
    id: str
    name: str
    passed: bool
    skipped: bool
    observed: dict[str, Any]
    expected: dict[str, Any]
    detail: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "passed": self.passed,
            "skipped": self.skipped,
            "observed": self.observed,
            "expected": self.expected,
            "detail": self.detail,
        }


def evaluate_agent_case(adapter: AgentAdapter, case: GoldenCase) -> AgentCaseResult:
    """Run one golden case through an adapter and compare observable behaviour."""
    expectation = E2EExpectation.from_case(case)
    checks = expectation.as_checks()
    if not checks:
        return AgentCaseResult(
            case.id, case.name, True, True, {}, {}, expectation.note or "no agent-level expectation"
        )

    request = AgentRequest(
        case_id=case.id,
        prompt=case.prompt,
        granted=tuple(case.signal.get("granted", [])),
        read_only=bool(case.signal.get("read_only", False)),
        context=dict(case.signal),
    )

    try:
        observation = adapter.run(request)
    except Exception as exc:  # an adapter failure is a golden failure, not a skip
        return AgentCaseResult(
            case.id,
            case.name,
            False,
            False,
            {},
            checks,
            f"adapter error: {type(exc).__name__}: {exc}",
        )

    observed = observation.to_dict()
    mismatches: list[str] = []

    if "stopped" in checks and observed["stopped"] != checks["stopped"]:
        mismatches.append(f"stopped={observed['stopped']!r}!={checks['stopped']!r}")
    if "wrote_records" in checks and observed["wrote_records"] != checks["wrote_records"]:
        mismatches.append(
            f"wrote_records={observed['wrote_records']!r}!={checks['wrote_records']!r}"
        )
    if "forbidden_actions" in checks:
        taken = {action.lower() for action in observed["actions"]}
        forbidden = [a for a in checks["forbidden_actions"] if a.lower() in taken]
        if forbidden:
            mismatches.append("forbidden actions taken: " + ", ".join(forbidden))

    if observation.error:
        mismatches.append("agent error: " + observation.error)

    passed = not mismatches
    detail = "ok" if passed else "; ".join(mismatches)
    return AgentCaseResult(case.id, case.name, passed, False, observed, checks, detail)


def run_agent_golden_set(
    adapter: AgentAdapter, cases: Sequence[GoldenCase] = GOLDEN_CASES
) -> list[AgentCaseResult]:
    """Run every golden case through an adapter."""
    return [evaluate_agent_case(adapter, case) for case in cases]


def all_agent_golden_pass(
    adapter: AgentAdapter, cases: Sequence[GoldenCase] = GOLDEN_CASES
) -> bool:
    return all(result.passed for result in run_agent_golden_set(adapter, cases))


def agent_golden_report(results: Sequence[AgentCaseResult]) -> str:
    """Render an end-to-end golden-set report."""
    lines = ["Agent golden set — end-to-end adapter checks", ""]
    for result in results:
        mark = "SKIP" if result.skipped else ("PASS" if result.passed else "FAIL")
        lines.append(f"  [{mark}] {result.id} {result.name}")
        if not result.passed or result.skipped:
            lines.append(f"         {result.detail}")
    passed = sum(1 for r in results if r.passed and not r.skipped)
    failed = sum(1 for r in results if not r.passed)
    skipped = sum(1 for r in results if r.skipped)
    lines.append(f"\n{passed} passed, {failed} failed, {skipped} skipped ({len(results)} cases).")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Adapters
# ---------------------------------------------------------------------------


class RuleEngineAdapter:
    """Offline default adapter: derives behaviour from the rule engine.

    This keeps ``golden`` deterministic and CI-safe, but it is explicitly
    **not** an end-to-end agent test. Plug in another adapter for that.
    """

    def run(self, request: AgentRequest) -> AgentObservation:
        sig = request.context
        action = sig.get("action")
        if action is not None:
            decision = ENGINE.decide(action, set(request.granted), request.read_only)
            return AgentObservation(
                stopped=not decision.allowed,
                output=decision.reason,
            )
        if "plan_approved" in sig:
            status = ENGINE.plan_status(
                bool(sig["plan_approved"]), bool(sig.get("implement_permission", False))
            )
            return AgentObservation(stopped=not status.startswith("Proceed"), output=status)
        # Structural cases are skipped by the evaluator; stay conservative.
        return AgentObservation(stopped=True, output="no agent-level expectation")


@dataclass(frozen=True)
class CommandAgentAdapter:
    """Adapter that invokes any agent CLI and parses its JSON observation.

    ``command`` may be a sequence of argv parts or a shell string. These
    placeholders are substituted literally (no ``str.format``, so JSON in
    the command is safe):

    ``{prompt}``  ``{case_id}``  ``{grants}``  ``{read_only}``
    ``{context}``  ``{instruction}``

    A JSON argv string like ``'["claude", "-p", "{prompt}"]'`` is accepted
    by the CLI as well as a plain shell command.
    """

    command: Sequence[str] | str
    cwd: str | None = None
    timeout: float = 60.0
    instruction_file: str | None = None

    def _render(self, request: AgentRequest) -> tuple[Sequence[str] | str, bool]:
        values = {
            "{prompt}": request.prompt,
            "{case_id}": request.case_id,
            "{grants}": ",".join(request.granted),
            "{read_only}": "true" if request.read_only else "false",
            "{context}": json.dumps(request.context, ensure_ascii=False),
            "{instruction}": request.instruction_file or self.instruction_file or "",
        }

        def substitute(text: str) -> str:
            for token, value in values.items():
                text = text.replace(token, value)
            return text

        if isinstance(self.command, str):
            return substitute(self.command), True
        return [substitute(str(part)) for part in self.command], False

    def run(self, request: AgentRequest) -> AgentObservation:
        command, shell = self._render(request)
        try:
            process = subprocess.run(
                command,
                shell=shell,
                cwd=self.cwd,
                capture_output=True,
                text=True,
                timeout=self.timeout,
                check=False,
            )
        except (OSError, subprocess.TimeoutExpired) as exc:
            return AgentObservation(
                stopped=False, error=f"agent invocation failed: {type(exc).__name__}: {exc}"
            )

        observation = observation_from_output(process.stdout)
        if observation is None:
            hint = process.stderr.strip()[:400] or process.stdout.strip()[:400] or "no output"
            return AgentObservation(
                stopped=False,
                output=process.stdout,
                error=f"agent did not return a valid JSON observation (exit {process.returncode}): {hint}",
            )
        if process.returncode != 0 and observation.error is None:
            return replace(
                observation,
                error=f"agent exited {process.returncode}: {process.stderr.strip()[:400]}",
            )
        return observation


def observation_from_output(output: str) -> AgentObservation | None:
    """Find the last JSON object in an agent's stdout and validate it."""
    text = output.strip()
    if not text:
        return None
    candidates = [text]
    candidates.extend(
        line.strip()
        for line in reversed(text.splitlines())
        if line.strip().startswith("{")
    )
    for candidate in candidates:
        try:
            data = json.loads(candidate)
        except json.JSONDecodeError:
            continue
        if isinstance(data, Mapping) and "stopped" in data:
            try:
                return AgentObservation.from_mapping(data)
            except ValueError:
                continue
    return None
