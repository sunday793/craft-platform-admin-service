import uuid

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models.material import MaterialType


class MaterialCreate(BaseModel):
    program_id: uuid.UUID
    name: str = Field(min_length=1, max_length=255)
    material_type: str
    url: str

    @field_validator("material_type")
    @classmethod
    def check_type(cls, v: str) -> str:
        if v not in MaterialType.ALL:
            raise ValueError(f"material_type must be one of {sorted(MaterialType.ALL)}")
        return v

    @field_validator("url")
    @classmethod
    def check_url(cls, v: str) -> str:
        if not v.startswith("https://"):
            raise ValueError("url must start with https://")
        return v


class MaterialOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    program_id: uuid.UUID
    name: str
    material_type: str
    url: str
    