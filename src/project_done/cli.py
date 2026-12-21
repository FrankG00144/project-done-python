"""Command-line interface for the Project Done rulebook.

Run with ``python -m project_done <command>``. Query commands are read-only;
``run-md --mode run`` and ``golden --adapter command`` intentionally execute
external processes, but neither modifies the source repository by itself.
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass
from typing import Sequence

from .engine import (
    ENGINE,
    PERMISSION_GATES,
    RISK_PROFILES,
    VERIFICATION_TIERS,
    WORKFLOW_NODES,
    WORKFLOW_TRANSITIONS,
)
from .model import PermissionAction, RiskLevel, SkillName, StoppingPoint, VerificationLevel
from .renderer import render_registry, render_skill, skill_outline


@dataclass(frozen=True)
class CommandOutput:
    """A command result with an explicit process exit code."""

    text: str
    exit_code: int = 0


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="project_done",
        description="Query the Project Done rulebook (verbatim Python port).",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("skills", help="List the three skills and their document counts")

    p_show = sub.add_parser("show", help="Show a skill outline")
    p_show.add_argument("skill", choices=[s.value for s in SkillName])

    p_rules = sub.add_parser("rules", help="List bullet rules of a skill")
    p_rules.add_argument("skill", choices=[s.value for s in SkillName])
    p_rules.add_argument("--section", help="Only rules under this section title")

    p_doc = sub.add_parser("doc", help="Print the verbatim Markdown of a document")
    p_doc.add_argument("skill", choices=[s.value for s in SkillName])
    p_doc.add_argument("path", help="Relative path, e.g. SKILL.md or references/planning.md")

    sub.add_parser("risk", help="Show the risk-tier table")
    sub.add_parser("verification", help="Show the verification-level table")
    sub.add_parser("permissions", help="Show actions requiring separate permission")
    sub.add_parser("workflow", help="Show the workflow nodes and transitions")
    sub.add_parser("stopping-points", help="Show stopping points from least to most authority")

    p_decide = sub.add_parser("decide", help="Check an action against the rulebook")
    p_decide.add_argument("action", choices=[a.value for a in PermissionAction])
    p_decide.add_argument("--grant", action="append", default=[], help="Explicitly granted action (repeatable)")
    p_decide.add_argument("--read-only", action="store_true", help="Assume a read-only instruction")

    p_plan = sub.add_parser("plan", help="Evaluate the two-key plan/implementation gate")
    p_plan.add_argument("--plan-approved", action="store_true")
    p_plan.add_argument("--implement-permission", action="store_true")

    sub.add_parser("next", help="Show workflow successors of a stage")
    sub.add_parser("export", help="Export rulebook Markdown to a directory")
    sub.add_parser("md-structure", help="List the Markdown docs that the Python port keeps")
    sub.add_parser("verify", help="Check verbatim fidelity of the embedded rulebook")

    p_golden = sub.add_parser(
        "golden", help="Run the golden set of rulebook regression cases"
    )
    p_golden.add_argument(
        "--adapter",
        choices=["engine", "command"],
        default="engine",
        help="engine (default, offline rule-engine check) or command (invoke a real agent CLI)",
    )
    p_golden.add_argument(
        "--agent-cmd",
        help=(
            "Agent command for --adapter command: a JSON argv array or a shell string. "
            "Placeholders: {prompt} {case_id} {grants} {read_only} {context} {instruction}"
        ),
    )
    p_golden.add_argument("--cwd", help="Working directory for the agent process")
    p_golden.add_argument(
        "--timeout", type=float, default=60.0, help="Agent call timeout in seconds"
    )
    p_golden.add_argument(
        "--instruction-file",
        default="AGENT.md",
        help="Path substituted for {instruction} (default: AGENT.md)",
    )
    p_golden.add_argument("--json", action="store_true", help="Emit results as JSON")

    p_agent = sub.add_parser("agent-plan", help="Parse a Markdown file into a semantic instruction plan")
    p_agent.add_argument("file", help="Path to the Markdown file")
    p_agent.add_argument("--json", action="store_true", help="Emit the plan as JSON")

    p_runmd = sub.add_parser("run-md", help="Run shell commands extracted from a Markdown file")
    p_runmd.add_argument("file", help="Path to the Markdown file (e.g. STRUCTURE.md)")
    p_runmd.add_argument(
        "--mode",
        choices=["list", "dry-run", "run"],
        default="dry-run",
        help="list commands, dry-run (default, safe), or actually run",
    )
    p_runmd.add_argument("--cwd", help="Working directory for run mode (default: the md file's directory)")

    p_next = sub._name_parser_map["next"]
    p_next.add_argument("stage")
    p_export = sub._name_parser_map["export"]
    p_export.add_argument("--out", default="md-export", help="Output directory")

    return parser


def _cmd_skills() -> str:
    lines = ["Three skills (verbatim rulebook):"]
    for skill in ENGINE.skills():
        lines.append(
            f"  - {skill.name.value}: {len(skill.documents)} documents "
            f"(1 entry + {len(skill.references)} references)"
        )
        lines.append(f"      {skill.description}")
    return "\n".join(lines)


def _cmd_rules(skill: str, section: str | None) -> str:
    rules = ENGINE.rules(skill, section)
    header = f"# Rules for {skill}" + (f" — section '{section}'" if section else "")
    return "\n".join([header, ""] + [f"- {rule}" for rule in rules])


def _cmd_doc(skill: str, path: str) -> str:
    try:
        return ENGINE.skill(skill).document(path).raw
    except KeyError as exc:
        return f"error: {exc}"


def _cmd_risk() -> str:
    lines = ["| Risk | Plan and acceptance |", "| --- | --- |"]
    for profile in RISK_PROFILES:
        lines.append(f"| {profile.example} | {profile.plan_and_acceptance} |")
    return "\n".join(lines)


def _cmd_verification() -> str:
    lines = ["| Level | Evidence |", "| --- | --- |"]
    for tier in VERIFICATION_TIERS:
        lines.append(f"| {tier.level.value} | {tier.evidence} |")
    return "\n".join(lines)


def _cmd_permissions() -> str:
    lines = ["| Action | Rule | Source |", "| --- | --- | --- |"]
    for gate in PERMISSION_GATES:
        lines.append(f"| {gate.action.value} | {gate.rule} | {gate.source} |")
    return "\n".join(lines)


def _cmd_workflow() -> str:
    lines = ["Nodes:", ""]
    lines.extend(f"  - {node}" for node in WORKFLOW_NODES)
    lines.extend(["", "Transitions:", ""])
    for edge in WORKFLOW_TRANSITIONS:
        label = f" [{edge.label}]" if edge.label else ""
        lines.append(f"  {edge.source} -> {edge.target}{label}")
    return "\n".join(lines)


def _cmd_stopping_points() -> str:
    return "\n".join(
        f"  {i}. {point.value}" for i, point in enumerate(StoppingPoint, start=1)
    )


def _cmd_decide(action: str, grants: list[str], read_only: bool) -> str:
    decision = ENGINE.decide(action, set(grants), read_only)
    status = "ALLOWED" if decision.allowed else "BLOCKED"
    return f"{status} [{decision.action.value}]\n{decision.reason}"


def _cmd_plan(plan_approved: bool, implement_permission: bool) -> str:
    return ENGINE.plan_status(plan_approved, implement_permission)


def _cmd_next(stage: str) -> str:
    successors = ENGINE.next_stage(stage)
    if not successors:
        return f"No successors for '{stage}' (terminal or unknown stage)."
    return f"From '{stage}': " + ", ".join(successors)


def _cmd_export(out: str) -> str:
    from pathlib import Path

    root = Path(out)
    files = render_registry(ENGINE.registry)
    for skill, documents in files.items():
        for rel, content in documents.items():
            target = root / skill / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content, encoding="utf-8")
    count = sum(len(docs) for docs in files.values())
    return f"Exported {count} verbatim Markdown documents to {root.resolve()}"


def _cmd_md_structure() -> str:
    from .docs_structure import HUMAN_DOCS

    lines = ["Markdown documents kept by the Python port:", ""]
    for path, purpose in HUMAN_DOCS:
        lines.append(f"  {path:<42} {purpose}")
    lines.extend(
        [
            "",
            "Skill rulebooks (SKILL.md + references/*.md) remain verbatim as Python",
            "data under src/project_done/content/ and can be exported with `export`.",
        ]
    )
    return "\n".join(lines)


def _cmd_verify() -> str:
    from .verify import verify_all

    report = verify_all()
    lines = ["Verbatim fidelity check:"]
    for name, ok, detail in report:
        lines.append(f"  [{'OK' if ok else 'FAIL'}] {name}: {detail}")
    if all(ok for _, ok, _ in report):
        lines.append("\nAll embedded rulebook text matches the original.")
    return "\n".join(lines)


def _cmd_run_md(path: str, mode: str, cwd: str | None) -> str:
    from .md_runner import run_markdown_file

    return run_markdown_file(path, mode=mode, cwd=cwd)


def _cmd_agent_plan(path: str, as_json: bool) -> str:
    from .md_agent import plan_from_file

    plan = plan_from_file(path)
    return plan.to_json() if as_json else plan.render()


def _parse_agent_command(raw: str) -> Sequence[str] | str:
    """Accept a JSON argv array or a plain shell command string."""
    stripped = raw.strip()
    if stripped.startswith("["):
        try:
            parsed = json.loads(stripped)
        except json.JSONDecodeError as exc:
            raise ValueError(f"--agent-cmd is not valid JSON argv: {exc}") from exc
        if not isinstance(parsed, list) or not parsed or not all(
            isinstance(item, (str, int, float)) for item in parsed
        ):
            raise ValueError("--agent-cmd JSON must be a non-empty array of strings")
        return [str(item) for item in parsed]
    return raw


def _cmd_golden(
    adapter_name: str,
    agent_cmd: str | None,
    cwd: str | None,
    timeout: float,
    instruction_file: str,
    as_json: bool,
) -> CommandOutput:
    from dataclasses import asdict

    if adapter_name == "engine":
        from .goldenset import golden_set_report, run_golden_set

        results = run_golden_set()
        text = json.dumps([asdict(r) for r in results], ensure_ascii=False, indent=2) if as_json else golden_set_report()
        return CommandOutput(text, 0 if all(r.passed for r in results) else 1)

    if not agent_cmd:
        return CommandOutput("error: --adapter command requires --agent-cmd", 2)

    from .agent_adapter import (
        CommandAgentAdapter,
        agent_golden_report,
        run_agent_golden_set,
    )

    adapter = CommandAgentAdapter(
        command=_parse_agent_command(agent_cmd),
        cwd=cwd,
        timeout=timeout,
        instruction_file=instruction_file,
    )
    results = run_agent_golden_set(adapter)
    text = (
        json.dumps([r.to_dict() for r in results], ensure_ascii=False, indent=2)
        if as_json
        else agent_golden_report(results)
    )
    return CommandOutput(text, 0 if all(r.passed for r in results) else 1)


def main(argv: Sequence[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    handlers = {
        "skills": lambda: _cmd_skills(),
        "show": lambda: skill_outline(ENGINE.skill(args.skill)),
        "rules": lambda: _cmd_rules(args.skill, args.section),
        "doc": lambda: _cmd_doc(args.skill, args.path),
        "risk": _cmd_risk,
        "verification": _cmd_verification,
        "permissions": _cmd_permissions,
        "workflow": _cmd_workflow,
        "stopping-points": _cmd_stopping_points,
        "decide": lambda: _cmd_decide(args.action, args.grant, args.read_only),
        "plan": lambda: _cmd_plan(args.plan_approved, args.implement_permission),
        "next": lambda: _cmd_next(args.stage),
        "export": lambda: _cmd_export(args.out),
        "md-structure": _cmd_md_structure,
        "verify": _cmd_verify,
        "run-md": lambda: _cmd_run_md(args.file, args.mode, args.cwd),
        "agent-plan": lambda: _cmd_agent_plan(args.file, args.json),
        "golden": lambda: _cmd_golden(
            args.adapter,
            args.agent_cmd,
            args.cwd,
            args.timeout,
            args.instruction_file,
            args.json,
        ),
    }

    try:
        output = handlers[args.command]()
    except (KeyError, StopIteration, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    if isinstance(output, CommandOutput):
        # Exit code 2 means a configuration/usage error; report it on stderr.
        stream = sys.stderr if output.exit_code == 2 else sys.stdout
        print(output.text, file=stream)
        return output.exit_code
    print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
