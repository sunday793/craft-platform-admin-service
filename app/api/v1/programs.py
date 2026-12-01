import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session as DBSession

from app.core.deps import get_db, require_admin
from app.schemas.program import ProgramCreate, ProgramOut
from app.services.program_service import create_program, publish_program

router = APIRouter(prefix="/programs", tags=["programs"])


@router.post("", response_model=ProgramOut, status_code=201)
def create(
    data: ProgramCreate,
    db: DBSession = Depends(get_db),
    _admin=Depends(require_admin),
) -> ProgramOut:
    program = create_program(db, data)
    return ProgramOut.model_validate(program)


@router.put("/{program_id}/publish", response_model=ProgramOut)
def publish(
    program_id: uuid.UUID,
    db: DBSession = Depends(get_db),
    _admin=Depends(require_admin),
) -> ProgramOut:
    program = publish_program(db, program_id)
    return ProgramOut.model_validate(program)
