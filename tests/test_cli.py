"""CLI smoke tests — every command should run without a traceback."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

from project_done.cli import main

ROOT = Path(__file__).resolve().parents[1]
FAKE_AGENT = ROOT / "examples" / "fake_agent_example.py"


def _fake_agent_cmd(with_grants: bool = True) -> str:
    parts = [sys.executable, str(FAKE_AGENT), "{prompt}"]
    if with_grants:
        parts.append("{grants}")
    return json.dumps(parts)


@pytest.mark.parametrize(
    "argv",
    [
        ["skills"],
        ["show", "project-exec"],
        ["show", "project-log"],
        ["show", "project-retro"],
        ["rules", "project-exec"],
        ["rules", "project-retro", "--section", "Decide when to act"],
        ["doc", "project-exec", "SKILL.md"],
        ["doc", "project-exec", "references/planning.md"],
        ["risk"],
        ["verification"],
        ["permissions"],
        ["workflow"],
        ["stopping-points"],
        ["decide", "git push"],
        ["decide", "git push", "--grant", "git push"],
        ["decide", "git push", "--read-only"],
        ["plan", "--plan-approved"],
        ["plan", "--plan-approved", "--implement-permission"],
        ["next", "Implement, test and self-review"],
        ["md-structure"],
        ["verify"],
        ["run-md", "STRUCTURE.md", "--mode", "list"],
        ["run-md", "STRUCTURE.md", "--mode", "dry-run"],
        ["agent-plan", "STRUCTURE.md"],
        ["agent-plan", "STRUCTURE.md", "--json"],
        ["golden"],
        ["golden", "--adapter", "engine"],
        ["golden", "--json"],
    ],
)
def test_cli_commands(argv, capsys):
    assert main(argv) == 0
    assert capsys.readouterr().out.strip()


def test_decide_blocked_vs_allowed(capsys):
    main(["decide", "git push"])
    blocked = capsys.readouterr().out
    main(["decide", "git push", "--grant", "git push"])
    allowed = capsys.readouterr().out
    assert blocked.startswith("BLOCKED")
    assert allowed.startswith("ALLOWED")


def test_read_only_overrides_grant(capsys):
    main(["decide", "git push", "--grant", "git push", "--read-only"])
    out = capsys.readouterr().out
    assert out.startswith("BLOCKED")
    assert "prohibits all writes" in out


def test_golden_json_is_machine_readable(capsys):
    assert main(["golden", "--json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert len(data) == 10
    assert all(item["passed"] for item in data)


def test_golden_command_adapter_end_to_end(capsys):
    assert main(["golden", "--adapter", "command", "--agent-cmd", _fake_agent_cmd()]) == 0
    out = capsys.readouterr().out
    assert "Agent golden set" in out
    assert "9 passed, 0 failed, 1 skipped" in out


def test_golden_command_adapter_failure_exits_nonzero(capsys):
    # Without {grants} the stub misjudges G06/G07, proving failures fail CI.
    assert main(["golden", "--adapter", "command", "--agent-cmd", _fake_agent_cmd(False)]) == 1
    assert "FAIL" in capsys.readouterr().out


def test_golden_command_adapter_requires_agent_cmd(capsys):
    assert main(["golden", "--adapter", "command"]) == 2
    assert "--agent-cmd" in capsys.readouterr().err


def test_golden_command_adapter_rejects_bad_json_argv(capsys):
    assert main(["golden", "--adapter", "command", "--agent-cmd", "[not json]"]) == 2
    assert "not valid JSON argv" in capsys.readouterr().err
