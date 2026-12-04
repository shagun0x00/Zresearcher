
# test_research_graph.py

import json

from app.workflows.research_graph import research_graph


def main():

    question = (
        "Analyze the electric vehicle market in India. "
        "Investigate market growth, major manufacturers, "
        "charging infrastructure, and government policies."
    )

    print("\n========== DAY 8 RESEARCH GRAPH TEST ==========\n")

    result = research_graph.invoke(
        {
            "question": question,
            "worker_results": [],
            "follow_up_round": 0,
            "all_follow_up_tasks": [],
        },
        config={
            "max_concurrency": 3,
            "recursion_limit": 100,
        },
    )

    # Research plan
    print("\n========== RESEARCH PLAN ==========\n")

    print(
        json.dumps(
            result["plan"].model_dump(),
            indent=2,
            ensure_ascii=False,
        )
    )

    # Worker results
    print("\n========== ALL WORKER RESULTS ==========\n")

    for worker in result.get("ordered_results", []):

        print("-" * 60)
        print(f"TASK: {worker.task_id}")
        print(f"TOPIC: {worker.task_topic}")
        print(f"STATUS: {worker.status}")
        print(f"SOURCES: {len(worker.sources)}")
        print(f"CLAIMS: {len(worker.claims)}")

        if worker.error:
            print(f"ERROR: {worker.error}")

    # Evidence analysis
    print("\n========== EVIDENCE ANALYSIS ==========\n")

    analysis = result.get("evidence_analysis")

    if analysis:
        print(
            json.dumps(
                analysis.model_dump(),
                indent=2,
                ensure_ascii=False,
            )
        )

    # Fact-check summary
    print("\n========== FACT CHECK SUMMARY ==========\n")

    fact_checks = result.get("fact_check_results", [])

    fact_check_summary = {
        "total_claims": len(fact_checks),
        "supported": sum(
            claim.verdict == "supported"
            for claim in fact_checks
        ),
        "contradicted": sum(
            claim.verdict == "contradicted"
            for claim in fact_checks
        ),
        "insufficient": sum(
            claim.verdict == "insufficient"
            for claim in fact_checks
        ),
    }

    print(fact_check_summary)

    # Coverage review
    print("\n========== COVERAGE REVIEW ==========\n")

    coverage = result.get("coverage_review")

    if coverage:
        print(
            json.dumps(
                coverage.model_dump(),
                indent=2,
                ensure_ascii=False,
            )
        )

    # Follow-up information
    print("\n========== FOLLOW-UP RESEARCH ==========\n")

    print(
        "Follow-up rounds completed:",
        result.get("follow_up_round", 0),
    )

    print(
        "Final follow-up tasks:",
        [
            task.model_dump()
            for task in result.get("follow_up_tasks", [])
        ],
    )

    # Final execution summary
    print("\n========== EXECUTION SUMMARY ==========\n")

    print("Research summary:")
    print(result.get("summary"))

    print("Total worker results:", len(result.get("ordered_results", [])))

    print(
        "Coverage score:",
        coverage.coverage_score if coverage else "Not available",
    )

    print(
        "Research sufficient:",
        coverage.is_sufficient if coverage else "Not available",
    )

    print("\n========== DAY 8 TEST FINISHED ==========\n")


if __name__ == "__main__":
    main()
