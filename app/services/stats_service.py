"""Service layer for statistics: data access only, no aggregation logic."""

from sqlalchemy import func, select
from sqlalchemy.orm import Session as DBSession

from app.calculations.stats import SessionRecord, build_overview
from app.models.program import Program
from app.models.session import Session as SessionModel
from app.models.user import User


def get_overview(db: DBSession, top_limit: int = 5) -> dict:
    """Fetch raw data from the database and delegate aggregation.

    Aggregation is implemented in :mod:`app.calculations.stats` and is kept
    free of database access on purpose.

    Args:
        db: Active SQLAlchemy session.
        top_limit: Maximum number of programs in ``top_programs``.

    Returns:
        The overview payload produced by
        :func:`app.calculations.stats.build_overview`.
    """
    statuses = list(db.scalars(select(Program.status)).all())

    # Specialists are non-admin users on the platform.
    specialists_total = db.scalar(
        select(func.count()).select_from(User).where(User.is_admin.is_(False))
    ) or 0

    # Join sessions with programs to expose human-readable program codes.
    rows = db.execute(
        select(Program.code, SessionModel.participants_count)
        .join(Program, Program.id == SessionModel.program_id)
    ).all()
    sessions = [
        SessionRecord(program_code=code, participants_count=int(cnt))
        for code, cnt in rows
    ]

    return build_overview(
        programs_statuses=statuses,
        specialists_total=specialists_total,
        sessions=sessions,
        top_limit=top_limit,
    )
