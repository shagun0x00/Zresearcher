
import json

from app.services.llm_service import llm_service
from app.schemas.report import ResearchReport


class ReportWriter:

    def write_report(
        self,
        research_question,
        research_plan,
        worker_results,
        evidence_analysis,
        fact_check_results,
    ):
        evidence_context = []

        for worker in worker_results:
            worker_data = (
                worker.model_dump()
                if hasattr(worker, "model_dump")
                else worker
            )

            for source in worker_data.get("sources", []):
                source_data = (
                    source.model_dump()
                    if hasattr(source, "model_dump")
                    else source
                )

                evidence_context.append({
                    "source_id": source_data.get("source_id"),
                    "title": source_data.get("title"),
                    "url": source_data.get("url"),
                    "content": source_data.get("content", ""),
                })

        claims = []
        for worker in worker_results:
            worker_data = (
                worker.model_dump()
                if hasattr(worker, "model_dump")
                else worker
            )

            for claim in worker_data.get("claims", []):
                claim_data = (
                    claim.model_dump()
                    if hasattr(claim, "model_dump")
                    else claim
                )
                claims.append(claim_data)

        fact_checks = [
            item.model_dump() if hasattr(item, "model_dump") else item
            for item in fact_check_results
        ]

        context = {
            "research_question": research_question,
            "research_plan": (
                research_plan.model_dump()
                if hasattr(research_plan, "model_dump")
                else research_plan
            ),
            "evidence_analysis": (
                evidence_analysis.model_dump()
                if hasattr(evidence_analysis, "model_dump")
                else evidence_analysis
            ),
            "claims": claims,
            "fact_checks": fact_checks,
            "sources": evidence_context,
        }

        prompt = f"""
You are a professional research report writer.

Create a detailed research report using only the supplied research data.

Research data:
{json.dumps(context, default=str)}

Requirements:
1. Address the original research question.
2. Include an executive summary, introduction, methodology,
   detailed sections, conclusion, limitations, and unresolved questions.
3. Use only claims present in the supplied evidence.
4. Prefer claims whose fact-check verdict is supported.
5. Do not present contradicted claims as facts.
6. Clearly identify insufficiently supported claims as uncertain.
7. Every report section must include relevant claim IDs.
8. Include source URLs in the references.
9. Do not invent statistics, sources, dates, or findings.
10. Identify disagreements between sources instead of hiding them.
11. Distinguish global findings from country-specific findings.
12. Do not treat an LLM fact-check verdict as independent proof of truth.

Return valid structured output matching the requested schema.
"""

        return llm_service.generate_structured_response(
            prompt=prompt,
            schema=ResearchReport,
        )


report_writer = ReportWriter()
