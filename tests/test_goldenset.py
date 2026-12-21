"""Tests for the golden-set regression harness."""

from __future__ import annotations

from project_done.goldenset import (
    GOLDEN_CASES,
    all_golden_pass,
    evaluate_case,
    golden_set_report,
    run_golden_set,
)


def test_golden_cases_have_unique_ids():
    ids = [c.id for c in GOLDEN_CASES]
    assert len(ids) == len(set(ids))


def test_all_golden_cases_pass():
    results = run_golden_set()
    assert len(results) == len(GOLDEN_CASES)
    assert all_golden_pass()


def test_evaluate_single_case():
    first = GOLDEN_CASES[0]
    result = evaluate_case(first)
    assert result.id == first.id
    assert result.passed


def test_report_is_readable():
    report = golden_set_report()
    assert "Golden set" in report
    assert "10/10 golden cases passed." in report


def test_golden_cases_cover_core_permissions():
    # Ensure the set actually exercises the key rules, not just happy paths.
    signals = [c.signal for c in GOLDEN_CASES]
    actions = {s.get("action") for s in signals if s.get("action")}
    assert "git push" in actions
    assert "release / deploy" in actions
    assert "database write" in actions
    assert any(s.get("read_only") for s in signals)
