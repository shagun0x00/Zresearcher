
from typing import Literal
from pydantic import BaseModel, Field


class ReportSection(BaseModel):
    heading: str
    content: str
    claim_ids: list[str] = Field(default_factory=list)


class ResearchReport(BaseModel):
    title: str
    executive_summary: str
    introduction: str
    methodology: str
    sections: list[ReportSection] = Field(min_length=1)
    conclusion: str
    limitations: list[str] = Field(default_factory=list)
    unresolved_questions: list[str] = Field(default_factory=list)
    references: list[str] = Field(default_factory=list)


class ReportAuditIssue(BaseModel):
    issue: str
    severity: Literal["low", "medium", "high"]
    section: str
    recommendation: str


class ReportAudit(BaseModel):
    is_acceptable: bool
    quality_score: int = Field(ge=0, le=100)
    issues: list[ReportAuditIssue] = Field(default_factory=list)
    missing_sections: list[str] = Field(default_factory=list)
    unsupported_claim_ids: list[str] = Field(default_factory=list)
    audit_summary: str
