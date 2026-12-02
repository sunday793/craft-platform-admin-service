"""Seed script: creates bootstrap admin, demo programs, specialists and sessions.

Run inside the app container after migrations:
    docker compose exec app python -m scripts.seed

The data is designed so that GET /api/v1/stats/overview reproduces the
example from the specification: 3 programs (2 published), 3 specialists,
3 sessions, 31 participants, top_programs = [prg_pine_9_11, prg_oak_7_9].
"""

from __future__ import annotations

import uuid

from sqlalchemy import select

from app.core.config import settings
from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models.program import Program, ProgramStatus
from app.models.session import Session as SessionModel
from app.models.user import User

# Fixed UUIDs keep seed idempotent and make sessions reference programs deterministically.
PRG_PINE = uuid.UUID("00000000-0000-0000-0000-00000000a001")
PRG_OAK = uuid.UUID("00000000-0000-0000-0000-00000000a002")
PRG_DRAFT = uuid.UUID("00000000-0000-0000-0000-00000000a003")


def get_or_create_admin(db) -> User:
    """Create bootstrap admin if missing."""
    user = db.scalar(select(User).where(User.email == settings.BOOTSTRAP_ADMIN_EMAIL))
    if user is not None:
        return user
    user = User(
        full_name="Platform Admin",
        email=settings.BOOTSTRAP_ADMIN_EMAIL,
        password_hash=hash_password(settings.BOOTSTRAP_ADMIN_PASSWORD),
        role="сотрудник соцучреждения",
        org_name="HQ",
        is_admin=True,
    )
    db.add(user)
    db.flush()
    return user


def get_or_create_specialist(db, email: str, full_name: str, role: str, org: str) -> User:
    """Create a non-admin specialist if missing."""
    user = db.scalar(select(User).where(User.email == email))
    if user is not None:
        return user
    user = User(
        full_name=full_name,
        email=email,
        password_hash=hash_password("specialist123"),
        role=role,
        org_name=org,
        is_admin=False,
    )
    db.add(user)
    db.flush()
    return user


def get_or_create_program(db, **kwargs) -> Program:
    """Create a program if missing (matched by unique code)."""
    program = db.scalar(select(Program).where(Program.code == kwargs["code"]))
    if program is not None:
        return program
    program = Program(**kwargs)
    db.add(program)
    db.flush()
    return program


def seed() -> None:
    """Populate the database with demo data required by the stats example."""
    db = SessionLocal()
    try:
        admin = get_or_create_admin(db)

        spec1 = get_or_create_specialist(
            db, "lib@example.com", "Анна Библиотекарь", "библиотекарь", "Библиотека №1"
        )
        spec2 = get_or_create_specialist(
            db, "ped@example.com", "Пётр Педагог", "педагог", "Школа №2"
        )
        spec3 = get_or_create_specialist(
            db, "soc@example.com", "Софья Соцработник", "сотрудник соцучреждения", "Центр семьи"
        )

        pine = get_or_create_program(
            db,
            id=PRG_PINE,
            code="prg_pine_9_11",
            title="Сосновая игрушка (9–11 лет)",
            description="Мастер-класс по сосне",
            age_min=9,
            age_max=11,
            duration_minutes=90,
            scenario="Вводная, практика, рефлексия",
            tree_type="сосна",
            craft_type="резьба",
            required_tools="лобзик, наждак",
            safety_instructions="Очки, перчатки, инструктаж",
            status=ProgramStatus.PUBLISHED,
        )
        oak = get_or_create_program(
            db,
            id=PRG_OAK,
            code="prg_oak_7_9",
            title="Дубовая поделка (7–9 лет)",
            description="Мастер-класс по дубу",
            age_min=7,
            age_max=9,
            duration_minutes=60,
            scenario="Вводная, практика",
            tree_type="дуб",
            craft_type="лепка",
            required_tools="глина, стек",
            safety_instructions="Инструктаж",
            status=ProgramStatus.PUBLISHED,
        )
        get_or_create_program(
            db,
            id=PRG_DRAFT,
            code="prg_birch_draft",
            title="Берёзовая заготовка (черновик)",
            description="",
            age_min=10,
            age_max=12,
            duration_minutes=45,
            scenario="",
            tree_type="берёза",
            craft_type="аппликация",
            required_tools="",
            safety_instructions="",
            status=ProgramStatus.DRAFT,
        )

        # Sessions: 2 for pine (12 + 12), 1 for oak (7) => 31 participants total.
        existing_sessions = db.scalar(select(SessionModel.id).limit(1))
        if existing_sessions is None:
            db.add_all([
                SessionModel(program_id=pine.id, specialist_id=spec1.id, participants_count=12),
                SessionModel(program_id=pine.id, specialist_id=spec2.id, participants_count=12),
                SessionModel(program_id=oak.id, specialist_id=spec3.id, participants_count=7),
            ])

        db.commit()
        print("Seed completed: admin, 3 specialists, 3 programs, 3 sessions.")
        print(f"Admin email: {settings.BOOTSTRAP_ADMIN_EMAIL}")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
    