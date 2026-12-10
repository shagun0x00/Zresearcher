
# app/db/models.py

from datetime import datetime, timezone

from sqlalchemy import (
    String,
    Text,
    Integer,
    Float,
    DateTime,
    ForeignKey,
    UniqueConstraint,
    ForeignKeyConstraint,
    JSON,
)

from sqlalchemy import (
    Column,
    Integer,
    ForeignKey,
    JSON,
    DateTime,
)

from sqlalchemy.orm import Mapped, mapped_column

from app.db.database import Base


def utc_now():
    return datetime.now(timezone.utc)


class ResearchRun(Base):

    __tablename__ = "research_runs"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True,
    )

    research_question: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    research_title: Mapped[str] = mapped_column(
        String(500),
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(30),
        default="completed",
        nullable=False,
    )

    research_plan: Mapped[dict] = mapped_column(
        JSON,
        nullable=False,
    )

    summary: Mapped[dict] = mapped_column(
        JSON,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        nullable=False,
    )


class ResearchTaskRecord(Base):

    __tablename__ = "research_tasks"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    run_id: Mapped[int] = mapped_column(
        ForeignKey("research_runs.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    task_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    topic: Mapped[str] = mapped_column(
        String(500),
        nullable=False,
    )

    description: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    priority: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    expected_output: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    error: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    __table_args__ = (
        UniqueConstraint(
            "run_id",
            "task_id",
            name="uq_research_task_per_run",
        ),
    )


class ResearchSourceRecord(Base):

    __tablename__ = "research_sources"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    run_id: Mapped[int] = mapped_column(
        ForeignKey("research_runs.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    task_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    source_id: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    title: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    url: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    snippet: Mapped[str] = mapped_column(
        Text,
        default="",
        nullable=False,
    )

    content: Mapped[str] = mapped_column(
        Text,
        default="",
        nullable=False,
    )

    content_source: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    published_date: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    retrieved_at: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    __table_args__ = (
        UniqueConstraint(
            "run_id",
            "source_id",
            name="uq_source_per_run",
        ),
        ForeignKeyConstraint(
            ["run_id", "task_id"],
            [
                "research_tasks.run_id",
                "research_tasks.task_id",
            ],
            ondelete="CASCADE",
        ),
    )


class EvidenceClaimRecord(Base):

    __tablename__ = "evidence_claims"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    run_id: Mapped[int] = mapped_column(
        ForeignKey("research_runs.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    claim_id: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    claim_text: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    source_id: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    supporting_passage: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    __table_args__ = (
        UniqueConstraint(
            "run_id",
            "claim_id",
            name="uq_claim_per_run",
        ),
        ForeignKeyConstraint(
            ["run_id", "source_id"],
            [
                "research_sources.run_id",
                "research_sources.source_id",
            ],
            ondelete="CASCADE",
        ),
    )


class FactCheckRecord(Base):

    __tablename__ = "fact_checks"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    run_id: Mapped[int] = mapped_column(
        ForeignKey("research_runs.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    claim_id: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    verdict: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    rationale: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    confidence: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )

    verification_method: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    __table_args__ = (
        UniqueConstraint(
            "run_id",
            "claim_id",
            name="uq_fact_check_per_claim",
        ),
        ForeignKeyConstraint(
            ["run_id", "claim_id"],
            [
                "evidence_claims.run_id",
                "evidence_claims.claim_id",
            ],
            ondelete="CASCADE",
        ),
    )


class EvidenceAnalysisRecord(Base):

    __tablename__ = "evidence_analyses"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    run_id: Mapped[int] = mapped_column(
        ForeignKey("research_runs.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
    )

    overview: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    key_findings: Mapped[list] = mapped_column(
        JSON,
        nullable=False,
    )

    evidence_gaps: Mapped[list] = mapped_column(
        JSON,
        nullable=False,
    )

    source_quality_notes: Mapped[list] = mapped_column(
        JSON,
        nullable=False,
    )

    claims_reviewed: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )


class ResearchReportRecord(Base):
    __tablename__ = "research_reports"

    id = Column(Integer, primary_key=True, index=True)
    run_id = Column(
        Integer,
        ForeignKey("research_runs.id"),
        unique=True,
        nullable=False,
    )
    report_data = Column(JSON, nullable=False)
    audit_data = Column(JSON, nullable=False)
    created_at = Column(
        DateTime(timezone=True),
        default=utc_now,
        nullable=False,
    )

class ResearchJob(Base):
    __tablename__ = "research_jobs"

    id = Column(Integer, primary_key=True, index=True)

    job_id = Column(
        String(36),
        unique=True,
        nullable=False,
        index=True,
    )

    research_question = Column(
        Text,
        nullable=False,
    )

    status = Column(
        String(30),
        nullable=False,
        default="queued",
        index=True,
    )

    current_stage = Column(
        String(100),
        nullable=True,
    )

    progress_events = Column(
        JSON,
        nullable=False,
        default=list,
    )

    result = Column(
        JSON,
        nullable=True,
    )

    research_run_id = Column(
        Integer,
        ForeignKey("research_runs.id", ondelete="SET NULL"),
        nullable=True,
    )

    error = Column(
        Text,
        nullable=True,
    )

    created_at = Column(
        DateTime(timezone=True),
        default=utc_now,
        nullable=False,
    )

    started_at = Column(
        DateTime(timezone=True),
        nullable=True,
    )

    completed_at = Column(
        DateTime(timezone=True),
        nullable=True,
    )