from unittest.mock import patch

from app.schemas.report import ResearchReport, ReportAudit
from app.agents.report_writer import report_writer
from app.agents.report_auditor import report_auditor
from app.agents import report_writer as writer_module
from app.agents import report_auditor as auditor_module


MOCK_REPORT = ResearchReport(
    title="Electric Vehicle Market Research",
    executive_summary="This report examines the electric vehicle market using collected research evidence.",
    introduction="The research evaluates market development and growth factors.",
    methodology="The research used web sources, extracted claims, and evidence assessment.",
    sections=[
        {
            "heading": "Market Analysis",
            "content": "The collected evidence indicates growth in the electric vehicle market.",
            "claim_ids": ["claim_1"],
        }
    ],
    conclusion="The available evidence indicates continued market development.",
    limitations=["Some sources contain incomplete information."],
    unresolved_questions=["How will future market demand develop?"],
    references=["https://example.com/ev-market"],
)

MOCK_AUDIT = ReportAudit(
    is_acceptable=True,
    quality_score=85,
    issues=[],
    missing_sections=[],
    unsupported_claim_ids=[],
    audit_summary="The report contains the required sections and references.",
)


def mock_llm_response(*args, **kwargs):
    schema = kwargs.get("schema")

    if schema is None and len(args) > 1:
        schema = args[1]

    if schema is ResearchReport:
        return MOCK_REPORT

    if schema is ReportAudit:
        return MOCK_AUDIT

    raise AssertionError(f"Unexpected schema passed to LLM: {schema}")


def test_report_writer():
    with patch.object(
        writer_module.llm_service,
        "generate_structured_response",
        side_effect=mock_llm_response,
    ):
        result = report_writer.write_report(
            research_question="What is the current state of the electric vehicle market?",
            research_plan={
                "research_title": "Electric Vehicle Market",
                "objectives": ["Analyze market growth", "Identify key drivers"],
                "tasks": [],
            },
            worker_results=[
                {
                    "task_id": 1,
                    "task_topic": "EV Market Analysis",
                    "status": "complete",
                    "sources": [
                        {
                            "source_id": "source_1",
                            "title": "EV Market Report",
                            "url": "https://example.com/ev-market",
                            "content": "The electric vehicle market continues to develop.",
                            "content_source": "webpage",
                        }
                    ],
                    "claims": [
                        {
                            "claim_id": "claim_1",
                            "claim_text": "The electric vehicle market is developing.",
                            "source_id": "source_1",
                            "supporting_passage": "The electric vehicle market continues to develop.",
                        }
                    ],
                }
            ],
            evidence_analysis={
                "overview": "Evidence indicates continued market development.",
                "key_findings": ["Market development is ongoing."],
                "evidence_gaps": [],
                "source_quality_notes": [],
                "claims_reviewed": 1,
            },
            fact_check_results=[
                {
                    "claim_id": "claim_1",
                    "claim_text": "The electric vehicle market is developing.",
                    "source_id": "source_1",
                    "verdict": "supported",
                    "rationale": "The passage supports the claim.",
                    "confidence": 0.9,
                }
            ],
        )

    if isinstance(result, dict):
        result = ResearchReport.model_validate(result)

    assert isinstance(result, ResearchReport)
    assert result.title
    assert len(result.sections) > 0
    assert "claim_1" in result.sections[0].claim_ids

    print("[PASSED] Report Writer generates a valid report")


def test_report_auditor():
    with patch.object(
        auditor_module.llm_service,
        "generate_structured_response",
        side_effect=mock_llm_response,
    ):
        result = report_auditor.audit_report(
            report=MOCK_REPORT.model_dump(),
            fact_check_results=[
                {
                    "claim_id": "claim_1",
                    "claim_text": "The electric vehicle market is developing.",
                    "verdict": "supported",
                    "rationale": "The passage supports the claim.",
                    "confidence": 0.9,
                }
            ],
        )

    if isinstance(result, dict):
        result = ReportAudit.model_validate(result)

    assert isinstance(result, ReportAudit)
    assert 0 <= result.quality_score <= 100
    assert isinstance(result.issues, list)

    print("[PASSED] Report Auditor returns a valid audit")


if __name__ == "__main__":
    print("\n========== DAY 9 AGENT TESTS ==========\n")

    test_report_writer()
    test_report_auditor()

    print("\n========== ALL DAY 9 AGENT TESTS PASSED ==========\n")