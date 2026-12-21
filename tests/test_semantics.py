"""Semantic-equivalence tests: the Python port must not lose any rule text."""

from __future__ import annotations

from project_done import ENGINE, SkillName
from project_done.engine import (
    PERMISSION_GATES,
    RISK_PROFILES,
    VERIFICATION_TIERS,
    WORKFLOW_TRANSITIONS,
)
from project_done.renderer import render_document
from project_done.verify import verify_all


EXPECTED_DOC_COUNTS = {
    SkillName.EXEC: 12,
    SkillName.LOG: 3,
    SkillName.RETRO: 4,
}


def test_all_three_skills_present():
    assert {s.name for s in ENGINE.skills()} == set(SkillName)


def test_document_counts():
    for skill in ENGINE.skills():
        assert len(skill.documents) == EXPECTED_DOC_COUNTS[skill.name]


def test_entry_points_have_matching_frontmatter():
    for skill in ENGINE.skills():
        assert skill.entry_point.is_entry_point
        assert skill.entry_point.frontmatter["name"] == skill.name.value


def test_verbatim_round_trip():
    for doc in ENGINE.registry.all_documents():
        assert render_document(doc) == doc.raw


def test_semantic_anchors_present():
    report = verify_all()
    anchors = [r for r in report if r[0].startswith("anchor:")]
    assert anchors and all(ok for _, ok, _ in anchors)


def test_source_comparison_passes_when_present():
    source = [r for r in verify_all() if "/" in r[0] and r[0].split("/")[0] in {s.value for s in SkillName}]
    assert all(ok for _, ok, _ in source)


def test_risk_tiers():
    assert {p.level.value for p in RISK_PROFILES} == {"low", "medium", "high"}
    assert "independent review" in ENGINE.risk_profile("high").plan_and_acceptance


def test_verification_tiers():
    assert len(VERIFICATION_TIERS) == 5
    assert "Compilation alone cannot prove that tests ran." in ENGINE.verification_tier(
        "static checks / source compilation / test compilation"
    ).evidence


def test_permission_gates_are_atomic():
    assert len(PERMISSION_GATES) == 20
    assert len({g.action for g in PERMISSION_GATES}) == len(PERMISSION_GATES)


def test_workflow_has_revise_and_issues_found_loops():
    labels = {edge.label for edge in WORKFLOW_TRANSITIONS if edge.label}
    assert {"Revise", "Issues found", "Yes"} <= labels


def test_rules_cover_bullets_and_numbered_steps():
    rules = ENGINE.rules(SkillName.EXEC, "Start or resume work")
    assert len(rules) == 4
    assert any("Agree on a plan before implementation" in r for r in rules)
