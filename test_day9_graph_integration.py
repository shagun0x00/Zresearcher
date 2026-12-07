import importlib
from unittest.mock import patch

rg = importlib.import_module("app.workflows.research_graph")

from app.schemas.research import ResearchPlan, ResearchTask, ResearchWorkerResult
from app.schemas.verification import EvidenceAnalysis
from app.schemas.coverage import CoverageReview
from app.schemas.report import (
    ResearchReport,
    ReportSection,
    ReportAudit,
)


def build_test_plan():
    tasks = [
        ResearchTask(
            task_id=i,
            topic=f"Research topic {i}",
            description=f"Investigate research topic number {i} in detail.",
            priority="high",
            expected_output="A summary of findings",
        )
        for i in range(1, 4)
    ]

    return ResearchPlan(
        research_title="Test Research",
        research_question="How does artificial intelligence affect business?",
        objectives=[
            "Identify business applications",
            "Evaluate business impact",
        ],
        tasks=tasks,
        scope="General business applications",
        assumptions=[],
    )


def build_worker_result(task):
    return ResearchWorkerResult(
        task_id=task.task_id,
        task_topic=task.topic,
        status="complete",
        sources=[],
        claims=[],
        unanswered_questions=[],
    )


def test_graph_integration():
    print("\n========== DAY 9 GRAPH INTEGRATION TEST ==========")

    plan = build_test_plan()

    analysis = EvidenceAnalysis(
        overview="Mock evidence analysis completed successfully.",
        key_findings=["Mock finding"],
        evidence_gaps=[],
        source_quality_notes=[],
        claims_reviewed=0,
    )

    coverage = CoverageReview(
        coverage_score=90,
        is_sufficient=True,
        covered_objectives=[
            "Identify business applications",
            "Evaluate business impact",
        ],
        missing_objectives=[],
        gaps=[],
        review_summary="Research objectives are sufficiently covered.",
    )

    report = ResearchReport(
        title="AI and Business Research",
        executive_summary="This is a mocked executive summary.",
        introduction="This is a mocked introduction.",
        methodology="This report uses mocked research evidence.",
        sections=[
            ReportSection(
                heading="Key Findings",
                content="Mock research findings.",
                claim_ids=[],
            )
        ],
        conclusion="This is a mocked conclusion.",
        limitations=["Mock data was used."],
        unresolved_questions=[],
        references=[],
    )

    audit = ReportAudit(
        is_acceptable=True,
        quality_score=95,
        issues=[],
        missing_sections=[],
        unsupported_claim_ids=[],
        audit_summary="The mocked report passed the audit.",
    )

    worker_calls = []

    def mock_research(task):
        worker_calls.append(task.task_id)
        return build_worker_result(task)

    with (
        patch.object(
            rg.planner_agent,
            "create_plan",
            return_value=plan,
        ),
        patch.object(
            rg.research_worker,
            "research",
            side_effect=mock_research,
        ),
        patch.object(
            rg.evidence_analyst,
            "analyze",
            return_value=analysis,
        ),
        patch.object(
            rg.fact_checker,
            "verify",
            return_value=[],
        ),
        patch.object(
            rg.coverage_reviewer,
            "review",
            return_value=coverage,
        ),
        patch.object(
            rg.report_writer,
            "write_report",
            return_value=report,
        ),
        patch.object(
            rg.report_auditor,
            "audit_report",
            return_value=audit,
        ),
    ):

        result = rg.research_graph.invoke(
            {
                "question": plan.research_question,
                "worker_results": [],
                "all_follow_up_tasks": [],
            },
            config={"max_concurrency": 3},
        )

    assert len(worker_calls) == 3, (
        f"Expected 3 worker calls, received {len(worker_calls)}"
    )
    print("[PASSED] Planner dispatched all three research tasks")

    assert len(result["ordered_results"]) == 3
    print("[PASSED] Worker results were aggregated")

    assert result["summary"]["total_tasks"] == 3
    assert result["summary"]["complete"] == 3
    print("[PASSED] Research summary generated")

    assert result["evidence_analysis"].claims_reviewed == 0
    print("[PASSED] Evidence analyst executed")

    assert result["fact_check_results"] == []
    print("[PASSED] Fact checker executed")

    assert result["coverage_review"].is_sufficient is True
    print("[PASSED] Coverage reviewer executed")

    assert result["report"]["title"] == report.title
    print("[PASSED] Report writer generated the report")

    assert result["report_audit"]["is_acceptable"] is True
    print("[PASSED] Report auditor completed the audit")

    print("\n========== ALL GRAPH INTEGRATION TESTS PASSED ==========")


if __name__ == "__main__":
    test_graph_integration()