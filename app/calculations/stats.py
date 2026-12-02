"""Pure calculation functions for platform statistics.

This module is intentionally free of database and HTTP dependencies.
Every function here is deterministic and can be tested in isolation.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class SessionRecord:
    """Minimal session representation required for aggregation.

    Attributes:
        program_code: Human-readable program identifier (e.g. ``prg_pine_9_11``).
        participants_count: Number of participants in the session.
    """

    program_code: str
    participants_count: int


def count_programs(programs_statuses: list[str]) -> tuple[int, int]:
    """Count total and published programs.

    Args:
        programs_statuses: Statuses of all programs.

    Returns:
        A tuple ``(total, published)``.
    """
    total = len(programs_statuses)
    published = sum(1 for s in programs_statuses if s == "опубликована")
    return total, published


def count_sessions_and_participants(sessions: list[SessionRecord]) -> tuple[int, int]:
    """Count total sessions and total participants.

    Args:
        sessions: Session records.

    Returns:
        A tuple ``(sessions_total, participants_total)``.
    """
    total_sessions = len(sessions)
    total_participants = sum(s.participants_count for s in sessions)
    return total_sessions, total_participants


def top_programs(sessions: list[SessionRecord], limit: int = 5) -> list[dict]:
    """Return top programs by sessions and participants.

    The ordering is deterministic:
        1. sessions descending,
        2. participants descending,
        3. program_code ascending.

    Args:
        sessions: Session records to aggregate.
        limit: Maximum number of programs to return.

    Returns:
        A list of dicts with keys ``program_id``, ``sessions``, ``participants``.
        ``program_id`` holds the program code, matching the API example.
    """
    agg: dict[str, dict[str, int]] = {}
    for s in sessions:
        item = agg.setdefault(s.program_code, {"sessions": 0, "participants": 0})
        item["sessions"] += 1
        item["participants"] += s.participants_count

    ordered = sorted(
        agg.items(),
        key=lambda kv: (-kv[1]["sessions"], -kv[1]["participants"], kv[0]),
    )
    return [
        {
            "program_id": code,
            "sessions": values["sessions"],
            "participants": values["participants"],
        }
        for code, values in ordered[:limit]
    ]


def build_overview(
    programs_statuses: list[str],
    specialists_total: int,
    sessions: list[SessionRecord],
    top_limit: int = 5,
) -> dict:
    """Build the full payload for ``GET /api/v1/stats/overview``.

    Args:
        programs_statuses: Statuses of all programs.
        specialists_total: Total number of specialists (non-admin users).
        sessions: Session records.
        top_limit: Maximum number of programs in ``top_programs``.

    Returns:
        A dict matching the ``StatsOverview`` response schema.
    """
    programs_total, programs_published = count_programs(programs_statuses)
    sessions_total, participants_total = count_sessions_and_participants(sessions)
    return {
        "programs_total": programs_total,
        "programs_published": programs_published,
        "specialists_total": specialists_total,
        "sessions_total": sessions_total,
        "participants_total": participants_total,
        "top_programs": top_programs(sessions, limit=top_limit),
    }
