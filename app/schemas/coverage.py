from typing import Literal
from pydantic import BaseModel, Field


class CoverageGap(BaseModel):
    gap: str = Field(min_length=5)
    importance: Literal["low", "medium", "high"]
    reason: str = Field(min_length=5)
    suggested_task: str = Field(min_length=10)


class CoverageReview(BaseModel):
    coverage_score: int = Field(ge=0, le=100)
    is_sufficient: bool
    covered_objectives: list[str] = Field(default_factory=list)
    missing_objectives: list[str] = Field(default_factory=list)
    gaps: list[CoverageGap] = Field(default_factory=list)
    review_summary: str = Field(min_length=10)


class CoverageReviewResult(BaseModel):
    review: CoverageReview
    follow_up_tasks: list[dict] = Field(default_factory=list)
    follow_up_round: int = Field(ge=0, le=2)
    loop_stopped: bool = False