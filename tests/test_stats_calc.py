"""Pure calculation tests: no HTTP, no database."""

from app.calculations.stats import SessionRecord, build_overview, top_programs


def test_build_overview_matches_spec_example():
    """The overview matches the example from the specification."""
    sessions = [
        SessionRecord("prg_pine_9_11", 12),
        SessionRecord("prg_pine_9_11", 12),
        SessionRecord("prg_oak_7_9", 7),
    ]
    out = build_overview(
        programs_statuses=["опубликована", "опубликована", "черновик"],
        specialists_total=3,
        sessions=sessions,
    )
    assert out["programs_total"] == 3
    assert out["programs_published"] == 2
    assert out["specialists_total"] == 3
    assert out["sessions_total"] == 3
    assert out["participants_total"] == 31
    assert out["top_programs"] == [
        {"program_id": "prg_pine_9_11", "sessions": 2, "participants": 24},
        {"program_id": "prg_oak_7_9", "sessions": 1, "participants": 7},
    ]


def test_top_programs_deterministic_tiebreak():
    """Ties are broken deterministically by program code."""
    sessions = [
        SessionRecord("prg_b", 5),
        SessionRecord("prg_a", 5),
    ]
    result = top_programs(sessions)
    assert [r["program_id"] for r in result] == ["prg_a", "prg_b"]


def test_count_programs_empty():
    """Empty input yields zeros."""
    assert build_overview([], 0, []) == {
        "programs_total": 0,
        "programs_published": 0,
        "specialists_total": 0,
        "sessions_total": 0,
        "participants_total": 0,
        "top_programs": [],
    }
    