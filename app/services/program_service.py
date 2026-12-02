import uuid

from fastapi import HTTPException, status
from sqlalchemy.orm import Session as DBSession

from app.models.program import Program, ProgramStatus
from app.schemas.program import ProgramCreate

REQUIRED_FOR_PUBLISH = ("scenario", "safety_instructions", "description")


def create_program(db: DBSession, data: ProgramCreate) -> Program:
    program = Program(
        code=data.code,
        title=data.title,
        description=data.description,
        age_min=data.age_min,
        age_max=data.age_max,
        duration_minutes=data.duration_minutes,
        scenario=data.scenario,
        tree_type=data.tree_type,
        craft_type=data.craft_type,
        required_tools=data.required_tools,
        safety_instructions=data.safety_instructions,
        status=ProgramStatus.DRAFT,
    )
    db.add(program)
    db.commit()
    db.refresh(program)
    return program


def publish_program(db: DBSession, program_id: uuid.UUID) -> Program:
    program = db.get(Program, program_id)
    if program is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="program not found"
        )

    if program.status == ProgramStatus.PUBLISHED:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="program already published"
        )

    missing = [
        field
        for field in REQUIRED_FOR_PUBLISH
        if not (getattr(program, field) or "").strip()
    ]
    if missing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"message": "missing required fields", "missing_fields": missing},
        )

    program.status = ProgramStatus.PUBLISHED
    db.commit()
    db.refresh(program)
    return program
