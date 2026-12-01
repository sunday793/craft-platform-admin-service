from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session as DBSession

from app.core.deps import get_db, require_admin
from app.schemas.material import MaterialCreate, MaterialOut
from app.services.material_service import create_material

router = APIRouter(prefix="/materials", tags=["materials"])


@router.post("", response_model=MaterialOut, status_code=201)
def create(
    data: MaterialCreate,
    db: DBSession = Depends(get_db),
    _admin=Depends(require_admin),
) -> MaterialOut:
    material = create_material(db, data)
    return MaterialOut.model_validate(material)
