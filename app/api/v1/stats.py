from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session as DBSession

from app.core.deps import get_db, require_admin
from app.schemas.stats import StatsOverview
from app.services.stats_service import get_overview

router = APIRouter(prefix="/stats", tags=["stats"])


@router.get("/overview", response_model=StatsOverview)
def overview(
    db: DBSession = Depends(get_db),
    _admin=Depends(require_admin),  # Admin-only endpoint.
) -> StatsOverview:
    """Return aggregated platform statistics."""
    return StatsOverview(**get_overview(db))
