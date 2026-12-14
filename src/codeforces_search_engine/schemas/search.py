from pydantic import BaseModel, ConfigDict, field_validator, computed_field
from datetime import datetime


class ProblemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    contest_id: int
    index: str
    name: str
    rating: int | None
    solved_count: int
    tags: list[str]

    @field_validator("tags", mode="before")
    @classmethod
    def extract_tag_names(cls, v):
        return [t.name if hasattr(t, "name") else t for t in v]

    @computed_field
    @property
    def url(self) -> str:
        return (
            f"https://codeforces.com/problemset/problem/{self.contest_id}/{self.index}"
        )


class PaginatedProblems(BaseModel):
    items: list[ProblemOut]
    total: int
    page: int
    size: int
    total_pages: int


class ContestOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    type: str
    phase: str
    duration_seconds: int
    start_time: datetime | None

    @computed_field
    @property
    def url(self) -> str:
        return f"https://codeforces.com/contest/{self.id}"


class PaginatedContests(BaseModel):
    items: list[ContestOut]
    total: int
    page: int
    size: int
    total_pages: int


class TagOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    problem_count: int
