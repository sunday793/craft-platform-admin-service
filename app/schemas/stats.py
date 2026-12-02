from pydantic import BaseModel


class TopProgram(BaseModel):
    program_id: str
    sessions: int
    participants: int


class StatsOverview(BaseModel):
    programs_total: int
    programs_published: int
    specialists_total: int
    sessions_total: int
    participants_total: int
    top_programs: list[TopProgram]
