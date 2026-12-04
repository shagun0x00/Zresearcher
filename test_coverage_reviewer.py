from app.schemas.coverage import CoverageReview, CoverageGap
from app.agents.coverage_reviewer import CoverageReviewer


def test_follow_up_tasks_created():

    reviewer = CoverageReviewer(llm_service=None)

    review = CoverageReview(
        coverage_score=65,
        is_sufficient=False,
        covered_objectives=["Market size"],
        missing_objectives=["Charging infrastructure"],
        gaps=[
            CoverageGap(
                gap="Charging infrastructure availability",
                importance="high",
                reason="Global charging network coverage is missing.",
                suggested_task=(
                    "Research public and private EV charging networks globally."
                ),
            )
        ],
        review_summary="Important charging infrastructure evidence is missing.",
    )

    tasks = reviewer.create_follow_up_tasks(
        review=review,
        existing_task_count=4,
        follow_up_round=0,
    )

    assert len(tasks) == 1
    assert tasks[0].task_id == 5

    print("[TEST PASSED] Follow-up task generation")
    print("Generated task:", tasks[0].model_dump())


def test_follow_up_stops_after_two_rounds():

    reviewer = CoverageReviewer(llm_service=None)

    review = CoverageReview(
        coverage_score=50,
        is_sufficient=False,
        covered_objectives=[],
        missing_objectives=["Market challenges"],
        gaps=[
            CoverageGap(
                gap="Market challenges",
                importance="high",
                reason="Evidence about market challenges is missing.",
                suggested_task="Investigate EV market challenges globally.",
            )
        ],
        review_summary="Further research is required.",
    )

    tasks = reviewer.create_follow_up_tasks(
        review=review,
        existing_task_count=4,
        follow_up_round=2,
    )

    assert tasks == []

    print("[TEST PASSED] Follow-up stops after two rounds")


if __name__ == "__main__":

    print("\n========== DAY 8 COVERAGE REVIEWER TEST ==========\n")

    test_follow_up_tasks_created()
    test_follow_up_stops_after_two_rounds()

    print("\n========== ALL TESTS PASSED ==========\n")