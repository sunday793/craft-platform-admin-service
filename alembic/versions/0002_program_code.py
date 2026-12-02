"""add program code

Revision ID: 0002_program_code
Revises: 0001_init
Create Date: 2026-01-01 00:00:00
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0002_program_code"
down_revision: Union[str, None] = "0001_init"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("programs", sa.Column("code", sa.String(64), nullable=True))
    # Backfill existing rows with a generated code, then enforce NOT NULL.
    op.execute("UPDATE programs SET code = 'prg_' || replace(id::text, '-', '') WHERE code IS NULL")
    op.alter_column("programs", "code", nullable=False)
    op.create_index("ix_programs_code", "programs", ["code"], unique=True)


def downgrade() -> None:
    op.drop_index("ix_programs_code", table_name="programs")
    op.drop_column("programs", "code")
    