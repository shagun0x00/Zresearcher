
# app/workflows/research_graph.py

import operator

from typing import Annotated
from typing_extensions import TypedDict, NotRequired

from langgraph.graph import StateGraph, START, END
from langgraph.types import Send

from app.agents.planner import planner_agent
from app.agents.researcher import research_worker
from app.agents.evidence_analyst import evidence_analyst
from app.agents.fact_checker import fact_checker
from app.agents.coverage_reviewer import coverage_reviewer
from app.agents.report_writer import report_writer
from app.agents.report_auditor import report_auditor

from app.graph import workflow
from app.schemas.research import (
    ResearchTask,
    ResearchPlan,
    ResearchWorkerResult,
)

from app.schemas.verification import (
    EvidenceAnalysis,
    VerifiedClaim,
)

from app.schemas.coverage import CoverageReview


class ResearchState(TypedDict):

    question: str

    plan: NotRequired[ResearchPlan]

    # Results from every initial and follow-up worker.
    worker_results: Annotated[
        list[ResearchWorkerResult],
        operator.add,
    ]

    ordered_results: NotRequired[
        list[ResearchWorkerResult]
    ]

    report: dict
    report_audit: dict

    summary: NotRequired[dict]

    evidence_analysis: NotRequired[EvidenceAnalysis]

    fact_check_results: NotRequired[list[VerifiedClaim]]

    coverage_review: NotRequired[CoverageReview]

    follow_up_tasks: NotRequired[list[ResearchTask]]

    all_follow_up_tasks: Annotated[list[ResearchTask], operator.add]

    follow_up_round: NotRequired[int]


class WorkerState(TypedDict):
    task: ResearchTask


# --------------------------------------------------
# 1. PLANNER
# --------------------------------------------------

def planner_node(state: ResearchState):

    print("\n[GRAPH] Planner node started")

    plan = planner_agent.create_plan(state["question"])

    print(
        f"[GRAPH] Planner created {len(plan.tasks)} tasks"
    )

    return {
        "plan": plan
    }


# --------------------------------------------------
# 2. RESEARCH WORKER
# --------------------------------------------------

def research_worker_node(state: WorkerState):

    task = state["task"]

    print(
        f"[GRAPH] Worker started: Task {task.task_id} - {task.topic}"
    )

    result = research_worker.research(task)

    print(
        f"[GRAPH] Worker finished: Task {task.task_id} - {result.status}"
    )

    return {
        "worker_results": [result]
    }


# --------------------------------------------------
# 3. INITIAL TASK DISPATCH
# --------------------------------------------------

def dispatch_research_tasks(state: ResearchState):

    plan = state["plan"]

    if not plan or not plan.tasks:
        return "no_tasks"

    tasks = plan.tasks[:6]

    return [
        Send(
            "research_worker",
            {"task": task},
        )
        for task in tasks
    ]

# --------------------------------------------------
# 4. FOLLOW-UP TASK DISPATCH
# --------------------------------------------------

def dispatch_follow_up_tasks(state: ResearchState):

    tasks = state.get("follow_up_tasks", [])

    if not tasks:
        print("[GRAPH] No follow-up tasks to dispatch.")
        return END

    print(
        f"[GRAPH] Dispatching {len(tasks)} follow-up tasks"
    )

    return [
        Send(
            "research_worker",
            {"task": task},
        )
        for task in tasks
    ]


# --------------------------------------------------
# 5. AGGREGATE ALL WORKER RESULTS
# --------------------------------------------------

def aggregate_results_node(state: ResearchState):

    results = sorted(
        state.get("worker_results", []),
        key=lambda result: result.task_id,
    )

    complete = sum(
        result.status == "complete"
        for result in results
    )

    partial = sum(
        result.status == "partial"
        for result in results
    )

    failed = sum(
        result.status == "failed"
        for result in results
    )

    summary = {
        "total_tasks": len(results),
        "complete": complete,
        "partial": partial,
        "failed": failed,
    }

    print("\n[GRAPH] Research aggregation completed")
    print(summary)

    return {
        "ordered_results": results,
        "summary": summary,
    }


# --------------------------------------------------
# 6. EVIDENCE ANALYST
# --------------------------------------------------

def evidence_analyst_node(state: ResearchState):

    print("\n[GRAPH] Evidence Analyst started")

    results = state.get("ordered_results", [])

    analysis = evidence_analyst.analyze(results)

    print(
        "[GRAPH] Evidence Analyst finished: "
        f"{analysis.claims_reviewed} claims reviewed"
    )

    return {
        "evidence_analysis": analysis
    }


# --------------------------------------------------
# 7. FACT CHECKER
# --------------------------------------------------

def fact_checker_node(state: ResearchState):

    print("\n[GRAPH] Fact Checker started")

    results = state.get("ordered_results", [])

    verified_claims = fact_checker.verify(results)

    supported = sum(
        claim.verdict == "supported"
        for claim in verified_claims
    )

    contradicted = sum(
        claim.verdict == "contradicted"
        for claim in verified_claims
    )

    insufficient = sum(
        claim.verdict == "insufficient"
        for claim in verified_claims
    )

    print(
        "[GRAPH] Fact Checker finished: "
        f"{supported} supported, "
        f"{contradicted} contradicted, "
        f"{insufficient} insufficient"
    )

    return {
        "fact_check_results": verified_claims
    }


# --------------------------------------------------
# 8. COVERAGE REVIEWER
# --------------------------------------------------

def coverage_reviewer_node(state: ResearchState):

    print("\n[GRAPH] Coverage Reviewer started")

    research_plan = state["plan"]

    review = coverage_reviewer.review(
        research_question=state["question"],
        objectives=research_plan.objectives,
        worker_results=state.get("ordered_results", []),
        evidence_analysis=state.get("evidence_analysis"),
        fact_check_results=state.get("fact_check_results", []),
    )

    print(
        f"[GRAPH] Coverage score: {review.coverage_score}/100"
    )

    print(
        f"[GRAPH] Research sufficient: {review.is_sufficient}"
    )

    print(
        f"[GRAPH] Identified gaps: {len(review.gaps)}"
    )

    return {
        "coverage_review": review
    }


# --------------------------------------------------
# 9. COVERAGE ROUTING
# --------------------------------------------------

def route_after_coverage_review(state: ResearchState):

    review = state["coverage_review"]

    current_round = state.get("follow_up_round", 0)

    if review.is_sufficient:

        print("[GRAPH] Coverage sufficient. Stopping loop.")

        return "end"

    if current_round >= 2:

        print("[GRAPH] Maximum follow-up rounds reached.")

        return "end"

    if not review.gaps:

        print("[GRAPH] No research gaps identified. Stopping loop.")

        return "end"

    print("[GRAPH] Coverage gaps found. Starting follow-up research.")

    return "follow_up"


# --------------------------------------------------
# 10. GENERATE FOLLOW-UP TASKS
# --------------------------------------------------

def generate_follow_up_tasks_node(state: ResearchState):

    current_round = state.get("follow_up_round", 0)

    print(
        f"\n[GRAPH] Generating follow-up tasks: round {current_round + 1}"
    )

    review = state["coverage_review"]

    existing_results = state.get("ordered_results", [])

    # Use the highest existing task ID to avoid ID collisions.
    existing_task_ids = [
        result.task_id
        for result in existing_results
    ]

    existing_task_count = max(
        existing_task_ids,
        default=0,
    )

    tasks = coverage_reviewer.create_follow_up_tasks(
        review=review,
        existing_task_count=existing_task_count,
        follow_up_round=current_round,
    )

    print(
        f"[GRAPH] Generated {len(tasks)} follow-up tasks"
    )

    for task in tasks:
        print(
            f"[GRAPH] Follow-up Task {task.task_id}: {task.topic}"
        )

    return {
        "follow_up_tasks": tasks,
        "all_follow_up_tasks": tasks,
        "follow_up_round": current_round + 1,
    }


def report_writer_node(state: ResearchState):
    print("[GRAPH] Report Writer started")

    report = report_writer.write_report(
        research_question=state["question"],
        research_plan=state["plan"],
        worker_results=state["ordered_results"],
        evidence_analysis=state["evidence_analysis"],
        fact_check_results=state["fact_check_results"],
    )

    return {
        "report": report.model_dump()
        if hasattr(report, "model_dump")
        else report
    }


def report_auditor_node(state: ResearchState):
    print("[GRAPH] Report Auditor started")

    audit = report_auditor.audit_report(
        report=state["report"],
        fact_check_results=state["fact_check_results"],
    )

    return {
        "report_audit": audit.model_dump()
        if hasattr(audit, "model_dump")
        else audit
    }

# --------------------------------------------------
# 11. BUILD RESEARCH GRAPH
# --------------------------------------------------

def build_research_graph():

    workflow = StateGraph(ResearchState)

    workflow.add_node(
        "planner",
        planner_node,
    )

    workflow.add_node(
        "research_worker",
        research_worker_node,
    )

    workflow.add_node(
        "aggregate_results",
        aggregate_results_node,
    )

    workflow.add_node(
        "evidence_analyst",
        evidence_analyst_node,
    )

    workflow.add_node(
        "fact_checker",
        fact_checker_node,
    )

    workflow.add_node(
        "coverage_reviewer",
        coverage_reviewer_node,
    )

    workflow.add_node(
        "generate_follow_up_tasks",
        generate_follow_up_tasks_node,
    )

    workflow.add_node("report_writer", report_writer_node)
    workflow.add_node("report_auditor", report_auditor_node)

    # Initial research
    workflow.add_edge(
        START,
        "planner",
    )

    workflow.add_conditional_edges(
        "planner",
        dispatch_research_tasks,
        {
            "no_tasks": END,
        },
    )

    # Shared worker execution and aggregation
    workflow.add_edge(
        "research_worker",
        "aggregate_results",
    )

    workflow.add_edge(
        "aggregate_results",
        "evidence_analyst",
    )

    workflow.add_edge(
        "evidence_analyst",
        "fact_checker",
    )

    # Fact checker -> coverage reviewer
    workflow.add_edge(
        "fact_checker",
        "coverage_reviewer",
    )

    # Coverage decision
    workflow.add_conditional_edges(
        "coverage_reviewer",
        route_after_coverage_review,
        {
            "end": "report_writer",
            "follow_up": "generate_follow_up_tasks",
        },
    )   

    # Generate and dispatch follow-up tasks
    workflow.add_conditional_edges(
        "generate_follow_up_tasks",
        dispatch_follow_up_tasks,
    )

    workflow.add_edge("report_writer", "report_auditor")
    workflow.add_edge("report_auditor", END)

    return workflow.compile()

research_graph = build_research_graph()
