from pydantic import ValidationError

from app.schemas.report import (
    ReportSection,
    ResearchReport,
    ReportAuditIssue,
    ReportAudit,
)

from app.agents.report_writer import (
    ReportWriter,
    report_writer,
)

from app.agents.report_auditor import (
    ReportAuditor,
    report_auditor,
)


def test_report_schema():

    section = ReportSection(
        heading="Market Analysis",
        content="The market has experienced significant growth.",
        claim_ids=["claim_1"],
    )

    report = ResearchReport(
        title="Electric Vehicle Market Research",
        executive_summary="This report analyzes the EV market.",
        introduction="The research examines market development.",
        methodology="Web-based evidence collection and analysis.",
        sections=[section],
        conclusion="The market continues to develop.",
        limitations=["Some sources contain incomplete data."],
        unresolved_questions=["What will future demand be?"],
        references=["https://example.com"],
    )

    assert report.title
    assert len(report.sections) == 1
    assert report.sections[0].claim_ids == ["claim_1"]

    print("[PASSED] ResearchReport schema")


def test_report_audit_schema():

    issue = ReportAuditIssue(
        issue="A claim lacks sufficient evidence.",
        severity="high",
        section="Market Analysis",
        recommendation="Provide stronger supporting evidence.",
    )

    audit = ReportAudit(
        is_acceptable=False,
        quality_score=65,
        issues=[issue],
        missing_sections=[],
        unsupported_claim_ids=["claim_2"],
        audit_summary="The report requires further review.",
    )

    assert audit.quality_score == 65
    assert len(audit.issues) == 1

    print("[PASSED] ReportAudit schema")


def test_invalid_audit_score():

    try:
        ReportAudit(
            is_acceptable=False,
            quality_score=150,
            issues=[],
            missing_sections=[],
            unsupported_claim_ids=[],
            audit_summary="Invalid score test.",
        )

    except ValidationError:
        print("[PASSED] Invalid audit score rejected")
        return

    raise AssertionError("Invalid audit score was accepted")


def test_agent_imports():

    assert isinstance(report_writer, ReportWriter)
    assert isinstance(report_auditor, ReportAuditor)

    assert hasattr(report_writer, "write_report")
    assert hasattr(report_auditor, "audit_report")

    print("[PASSED] Report Writer import")
    print("[PASSED] Report Auditor import")


if __name__ == "__main__":

    print("\n========== DAY 9 COMPONENT TESTS ==========\n")

    test_report_schema()
    test_report_audit_schema()
    test_invalid_audit_score()
    test_agent_imports()

    print("\n========== ALL DAY 9 COMPONENT TESTS PASSED ==========\n")