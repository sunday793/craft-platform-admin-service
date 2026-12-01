import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class MaterialType:
    TEXT = "текст"
    PRESENTATION = "презентация"
    VIDEO = "видео"
    QUIZ = "квиз"
    INSTRUCTION = "инструкция"
    PHOTO = "фотография"
    MATERIALS_LIST = "перечень материалов"

    ALL = {TEXT, PRESENTATION, VIDEO, QUIZ, INSTRUCTION, PHOTO, MATERIALS_LIST}


class Material(Base):
    __tablename__ = "materials"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    program_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("programs.id", ondelete="CASCADE"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    material_type: Mapped[str] = mapped_column(String(64), nullable=False)
    url: Mapped[str] = mapped_column(String(2048), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    program: Mapped["Program"] = relationship(back_populates="materials")
    