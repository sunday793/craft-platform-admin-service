from sqlalchemy import func, select
from sqlalchemy.orm import Session as DBSession

from app.calculations.stats import SessionRecord, build_overview
from app.models.program import Program
from app.models.session import Session as SessionModel
from app.models.user import User


def get_overview(db: DBSession, top_limit: int = 5) -> dict:
    statuses = list(db.scalars(select(Program.status)).all())

    specialists_total = db.scalar(
        select(func.count()).select_from(User).where(User.is_admin.is_(False))
    ) or 0

    rows = db.execute(
        select(SessionModel.program_id, SessionModel.participants_count)
    ).all()
    sessions = [
        SessionRecord(program_id=str(pid), participants_count=int(cnt))
        for pid, cnt in rows
    ]

    return build_overview(
        programs_statuses=statuses,
        specialists_total=specialists_total,
        sessions=sessions,
        top_limit=top_limit,
    )
