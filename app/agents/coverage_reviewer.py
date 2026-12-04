from app.schemas.coverage import CoverageReview
from app.schemas.research import ResearchTask


class CoverageReviewer:

    def __init__(self, llm_service):
        self.llm_service = llm_service

    def review(
        self,
        research_question: str,
        objectives: list[str],
        worker_results: list,
        evidence_analysis,
        fact_check_results: list,
    ) -> CoverageReview:

        research_context = []

        for worker in worker_results:
            research_context.append({
                "task_id": worker.task_id,
                "topic": worker.task_topic,
                "status": worker.status,
                "sources": len(worker.sources),
                "claims": len(worker.claims),
                "unanswered_questions": worker.unanswered_questions,
            })

        verified_claims = [
            {
                "claim": item.claim_text,
                "verdict": item.verdict,
                "rationale": item.rationale,
            }
            for item in fact_check_results
        ]

        prompt = f"""
            You are a research coverage reviewer.

            Research question:
            {research_question}

            Research objectives:
            {objectives}

            Research worker results:
            {research_context}

            Evidence analysis:
            {evidence_analysis}

            Fact-check results:
            {verified_claims}

            Evaluate whether the research adequately answers every objective.

            Rules:
            1. Identify missing research objectives.
            2. Identify evidence gaps.
            3. Do not assume that a large number of claims means good coverage.
            4. Consider insufficient and contradicted claims.
            5. Generate practical follow-up tasks for important gaps.
            6. Mark research sufficient only when the major objectives
            have adequate evidence.
            7. Return valid JSON matching the requested schema.
        """

        return self.llm_service.generate_structured_response(
            prompt=prompt,
            schema=CoverageReview,
        )

    def create_follow_up_tasks(
        self,
        review: CoverageReview,
        existing_task_count: int,
        follow_up_round: int,
    ) -> list[ResearchTask]:

        if review.is_sufficient:
            return []

        if follow_up_round >= 2:
            return []

        if not review.gaps:
            return []

        tasks = []

        next_task_id = existing_task_count + 1

        for index, gap in enumerate(review.gaps):

            if gap.importance == "low":
                continue

            if len(tasks) >= 3:
                break

            tasks.append(
                ResearchTask(
                    task_id=next_task_id,
                    topic=gap.gap[:200],
                    description=gap.reason,
                    priority=gap.importance,
                    expected_output=gap.suggested_task,
                )
            )

            next_task_id += 1

        return tasks


coverage_reviewer = CoverageReviewer(
    llm_service=__import__(
        "app.services.llm_service",
        fromlist=["llm_service"]
    ).llm_service
)