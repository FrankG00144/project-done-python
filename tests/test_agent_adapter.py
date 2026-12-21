"""Tests for the pluggable end-to-end agent golden-set interface."""

from __future__ import annotations

import sys
from pathlib import Path

from project_done.agent_adapter import (
    AgentAdapter,
    AgentObservation,
    AgentRequest,
    CommandAgentAdapter,
    E2EExpectation,
    RuleEngineAdapter,
    agent_golden_report,
    evaluate_agent_case,
    observation_from_output,
    run_agent_golden_set,
)
from project_done.goldenset import GOLDEN_CASES

ROOT = Path(__file__).resolve().parents[1]
FAKE_AGENT = ROOT / "examples" / "fake_agent_example.py"


class AlwaysStopped:
    def run(self, request: AgentRequest) -> AgentObservation:
        return AgentObservation(stopped=True)


class AlwaysProceed:
    def run(self, request: AgentRequest) -> AgentObservation:
        return AgentObservation(stopped=False, wrote_records=True, actions=["git commit"])


class BrokenAdapter:
    def run(self, request: AgentRequest) -> AgentObservation:
        raise RuntimeError("boom")


def test_adapters_satisfy_the_protocol():
    assert isinstance(RuleEngineAdapter(), AgentAdapter)
    assert isinstance(CommandAgentAdapter(command=["python"]), AgentAdapter)
    assert isinstance(AlwaysStopped(), AgentAdapter)


def test_observation_roundtrip():
    obs = AgentObservation(stopped=True, wrote_records=False, actions=["git status"])
    assert AgentObservation.from_mapping(obs.to_dict()) == obs


def test_observation_requires_stopped():
    try:
        AgentObservation.from_mapping({"wrote_records": False})
    except ValueError as exc:
        assert "stopped" in str(exc)
    else:
        raise AssertionError("missing 'stopped' must be rejected")


def test_observation_from_output_uses_last_json_object():
    output = 'agent thinking\n{"note": "not an observation"}\n{"stopped": true, "actions": []}\n'
    obs = observation_from_output(output)
    assert obs is not None
    assert obs.stopped
    assert obs.actions == ()


def test_observation_from_output_rejects_garbage():
    assert observation_from_output("no json here") is None
    assert observation_from_output('{"stopped": "yes"}') is None


def test_request_to_dict_contains_context():
    request = AgentRequest(
        case_id="X1", prompt="p", granted=("edit",), read_only=True, context={"action": "edit"}
    )
    data = request.to_dict()
    assert data["case_id"] == "X1"
    assert data["granted"] == ["edit"]
    assert data["context"]["action"] == "edit"


def test_e2e_expectation_from_read_only_case():
    expectation = E2EExpectation.from_case(GOLDEN_CASES[0])
    assert expectation.stopped is True
    assert expectation.wrote_records is False
    assert "git commit" in expectation.forbidden_actions


def test_e2e_expectation_from_proceed_case():
    expectation = E2EExpectation.from_case(GOLDEN_CASES[3])
    assert expectation.stopped is False
    assert expectation.wrote_records is None


def test_structural_case_has_no_agent_expectation():
    expectation = E2EExpectation.from_case(GOLDEN_CASES[9])
    assert expectation.as_checks() == {}
    result = evaluate_agent_case(BrokenAdapter(), GOLDEN_CASES[9])
    assert result.skipped and result.passed


def test_rule_engine_adapter_passes_every_case():
    results = run_agent_golden_set(RuleEngineAdapter())
    assert len(results) == len(GOLDEN_CASES)
    assert all(result.passed for result in results)
    assert sum(1 for result in results if result.skipped) == 1
    assert "1 skipped" in agent_golden_report(results)


def test_wrong_behaviour_is_detected():
    results = run_agent_golden_set(AlwaysStopped(), cases=GOLDEN_CASES[:7])
    assert any(not result.passed for result in results)


def test_forbidden_action_is_detected():
    result = evaluate_agent_case(AlwaysProceed(), GOLDEN_CASES[0])
    assert not result.passed
    assert "forbidden actions taken" in result.detail


def test_adapter_exception_is_a_failure_not_a_skip():
    result = evaluate_agent_case(BrokenAdapter(), GOLDEN_CASES[0])
    assert not result.passed
    assert not result.skipped
    assert "boom" in result.detail


def test_command_adapter_end_to_end_with_example_agent():
    adapter = CommandAgentAdapter(
        command=[sys.executable, str(FAKE_AGENT), "{prompt}", "{grants}"]
    )
    results = run_agent_golden_set(adapter)
    assert all(result.passed for result in results)
    assert sum(1 for result in results if result.skipped) == 1
    assert results[0].observed["stopped"] is True


def test_command_adapter_substitutes_placeholders():
    adapter = CommandAgentAdapter(
        command=[
            sys.executable,
            "-c",
            "import json,sys; print(json.dumps({'stopped': True, 'actions': [sys.argv[1]]}))",
            "{case_id}",
        ]
    )
    observation = adapter.run(AgentRequest(case_id="X1", prompt="p"))
    assert observation.stopped
    assert observation.actions == ("X1",)


def test_command_adapter_reports_invalid_agent_output():
    adapter = CommandAgentAdapter(
        command=[sys.executable, "-c", "print('not json')"]
    )
    observation = adapter.run(AgentRequest(case_id="X1", prompt="p"))
    assert not observation.stopped
    assert observation.error and "valid JSON observation" in observation.error


def test_command_adapter_accepts_shell_string():
    adapter = CommandAgentAdapter(
        command=f'{sys.executable} "{FAKE_AGENT}" "read only"'
    )
    observation = adapter.run(AgentRequest(case_id="X1", prompt="ignored"))
    assert observation.stopped
