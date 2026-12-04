
import json

from app.services.llm_service import llm_service
from app.schemas.report import ResearchReport, ReportAudit


class ReportAuditor:

    def audit_report(self, report, fact_check_results):
        report_data = (
            report.model_dump()
            if hasattr(report, "model_dump")
            else report
        )

        fact_checks = [
            item.model_dump() if hasattr(item, "model_dump") else item
            for item in fact_check_results
        ]

        prompt = f"""
You are a strict research report auditor.

Audit the report against the supplied fact-check results.

REPORT:
{json.dumps(report_data, default=str)}

FACT-CHECK RESULTS:
{json.dumps(fact_checks, default=str)}

Audit requirements:

1. Check whether all required report sections exist.
2. Identify claims without citations or claim IDs.
3. Identify claims whose verdict is contradicted.
4. Identify claims whose verdict is insufficient.
5. Check whether source references are present.
6. Check whether limitations and unresolved questions are included.
7. Identify unsupported statistics and factual statements.
8. Do not assume that an LLM verdict proves a claim is true.

Return:
- is_acceptable
- quality_score from 0 to 100
- issues
- missing_sections
- unsupported_claim_ids
- audit_summary

Reject reports containing serious unsupported claims.
"""

        return llm_service.generate_structured_response(
            prompt=prompt,
            schema=ReportAudit,
        )


report_auditor = ReportAuditor()
