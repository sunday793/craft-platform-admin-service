from fastapi import HTTPException, status
from sqlalchemy.orm import Session as DBSession

from app.models.material import Material
from app.models.program import Program, ProgramStatus
from app.schemas.material import MaterialCreate


def create_material(db: DBSession, data: MaterialCreate) -> Material:
    program = db.get(Program, data.program_id)
    if program is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="program not found"
        )

    if program.status != ProgramStatus.PUBLISHED:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="program is not published; cannot attach materials",
        )

    material = Material(
        program_id=data.program_id,
        name=data.name,
        material_type=data.material_type,
        url=data.url,
    )
    db.add(material)
    db.commit()
    db.refresh(material)
    return material
