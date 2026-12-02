import uuid

from pydantic import BaseModel, ConfigDict, Field, model_validator


class ProgramCreate(BaseModel):
    code: str = Field(min_length=1, max_length=64)
    title: str = Field(min_length=1, max_length=255)
    description: str = ""
    age_min: int = Field(ge=0, le=120)
    age_max: int = Field(ge=0, le=120)
    duration_minutes: int = Field(gt=0)
    scenario: str = ""
    tree_type: str | None = None
    craft_type: str | None = None
    required_tools: str | None = None
    safety_instructions: str = ""

    @model_validator(mode="after")
    def check_age_range(self) -> "ProgramCreate":
        if self.age_max < self.age_min:
            raise ValueError("age_max must be >= age_min")
        return self


class ProgramOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    code: str
    title: str
    description: str
    age_min: int
    age_max: int
    duration_minutes: int
    scenario: str
    tree_type: str | None
    craft_type: str | None
    required_tools: str | None
    safety_instructions: str
    status: str


class PublishMissingFields(BaseModel):
    detail: str = "missing required fields"
    missing_fields: list[str]
