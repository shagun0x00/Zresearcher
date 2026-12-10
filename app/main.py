
# Main entry point for our FastAPI app. Wires up all the agents and endpoints.
from fastapi import FastAPI
from datetime import datetime, timezone
import asyncio
import json

from fastapi.responses import StreamingResponse

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.agents.planner import planner_agent
from app.schemas.research import ResearchPlan

from app.services.llm_service import (
    llm_service,
    LLMServiceError,
)

from sqlalchemy import select

from app.db.database import SessionLocal

from app.db.models import (
    ResearchRun,
    ResearchTaskRecord,
    ResearchSourceRecord,
    EvidenceClaimRecord,
    FactCheckRecord,
    EvidenceAnalysisRecord,
    ResearchReportRecord,
)

from app.db.database import check_database_connection
from app.services.persistence_service import persistence_service

from app.agents.researcher import run_research_tasks_parallel

from app.schemas.research import (
    ResearchPlan,
    ResearchWorkerResult,
)
from app.workflows.research_graph import research_graph
from app.services.job_manager import job_manager

from fastapi import HTTPException

from app.workflows.research_graph import research_graph
from app.services.llm_service import LLMServiceError

app = FastAPI(
    title="Autonomous AI Research Team",
    description="Multi-agent AI research application",
    version="0.1.0",
)


# Incoming prompt payload for generic LLM calls
class PromptRequest(BaseModel):
    prompt: str = Field(
        min_length=5,
        max_length=10000
    )

# Payload when someone asks a specific research question
class ResearchQuestionRequest(BaseModel):
    question: str = Field(
        min_length=5,
        max_length=2000
    )


# Quick health check for Docker/k8s probes
@app.get("/health")
def health():
    return {
        "status": "healthy",
        "application": "Autonomous AI Research Team",
    }


# Root check just to see if the server is awake and kicking
@app.get("/")
async def root():
    return {
        "message": "Research Agent API is running",
        "status": "online",
        "timestamp": datetime.now(timezone.utc).isoformat()
    }


# Simple sandbox endpoint to test raw prompts against the LLM
@app.post("/api/test-llm")
async def test_llm(request: PromptRequest):

    try:
        # Run in thread so we don't block the event loop
        result = await asyncio.to_thread(
            llm_service.generate_response,
            request.prompt,
        )

        return {
            "success": True,
            "response": result,
        }

    except LLMServiceError:
        raise HTTPException(
            status_code=502,
            detail="LLM provider request failed.",
        )

# Endpoint to kick off a brand new research plan given a topic
@app.post("/api/plan", response_model=ResearchPlan)
async def create_research_plan(
    request: ResearchQuestionRequest
):
    try:
        # Let the planner agent break down the question into concrete tasks
        plan = await asyncio.to_thread(
            planner_agent.create_plan,
            request.question,
        )

        return plan

    except ValueError as exc:
        # Bad input from the user, let them know why
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        )

    except LLMServiceError:
        # OpenRouter or the underlying provider threw a fit
        raise HTTPException(
            status_code=502,
            detail="Research planning failed because the LLM provider failed.",
        )

    except Exception:
        # Catch-all for unexpected gremlins
        raise HTTPException(
            status_code=500,
            detail="Unexpected research planner error.",
        )

@app.post(
    "/api/research",
    response_model=list[ResearchWorkerResult],
)
async def execute_research(plan: ResearchPlan):

    try:
        results = await asyncio.to_thread(
            run_research_tasks_parallel,
            plan.tasks,
        )

        return results

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Research execution failed.",
        )

def research_event_stream(question: str):
    def send_event(event_type, **data):
        payload = {"type": event_type, **data}
        return f"data: {json.dumps(payload, default=str, ensure_ascii=False)}\n\n"

    def make_signature(value):
        if hasattr(value, "model_dump"):
            value = value.model_dump()
        return json.dumps(value, sort_keys=True, default=str)

    def to_dict(value):
        if hasattr(value, "model_dump"):
            return value.model_dump()
        return value

    initial_state = {
        "question": question,
        "worker_results": [],
        "all_follow_up_tasks": [],
    }

    # These variables belong to this research request only.
    planner_event_sent = False
    previous_worker_count = 0
    previous_aggregation = None
    previous_analysis = None
    previous_fact_check = None
    previous_coverage = None
    previous_follow_up_count = 0
    report_event_sent = False
    audit_event_sent = False

    final_state = None

    try:
        yield send_event(
            "progress",
            stage="Research",
            message="Research request received. Preparing the workflow."
        )

        for state in research_graph.stream(
            initial_state,
            config={"max_concurrency": 3},
            stream_mode="values",
        ):
            final_state = state

            # 1. Planner
            if state.get("plan") and not planner_event_sent:
                yield send_event(
                    "progress",
                    stage="Research Planner",
                    message="Research plan created successfully."
                )
                planner_event_sent = True

            # 2. Research workers
            worker_results = state.get("worker_results", [])
            worker_count = len(worker_results)

            if worker_count > previous_worker_count:
                yield send_event(
                    "progress",
                    stage="Research Workers",
                    message=f"{worker_count} research task result(s) received."
                )
                previous_worker_count = worker_count

            # 3. Result aggregation
            ordered_results = state.get("ordered_results")

            if ordered_results is not None:
                current_signature = make_signature(ordered_results)

                if current_signature != previous_aggregation:
                    yield send_event(
                        "progress",
                        stage="Evidence Collection",
                        message="Research results have been organized."
                    )
                    previous_aggregation = current_signature

            # 4. Evidence analysis
            evidence_analysis = state.get("evidence_analysis")

            if evidence_analysis is not None:
                current_signature = make_signature(evidence_analysis)

                if current_signature != previous_analysis:
                    yield send_event(
                        "progress",
                        stage="Evidence Analyst",
                        message="Evidence analysis completed."
                    )
                    previous_analysis = current_signature

            # 5. Fact checking
            fact_check_results = state.get("fact_check_results")

            if fact_check_results is not None:
                current_signature = make_signature(fact_check_results)

                if current_signature != previous_fact_check:
                    yield send_event(
                        "progress",
                        stage="Fact Checker",
                        message="Evidence-based claim review completed."
                    )
                    previous_fact_check = current_signature

            # 6. Coverage review
            coverage_review = state.get("coverage_review")

            if coverage_review is not None:
                current_signature = make_signature(coverage_review)

                if current_signature != previous_coverage:
                    yield send_event(
                        "progress",
                        stage="Coverage Reviewer",
                        message="Research coverage review completed."
                    )
                    previous_coverage = current_signature

            # 7. Follow-up research tasks
            all_follow_up_tasks = state.get("all_follow_up_tasks", [])
            follow_up_count = len(all_follow_up_tasks)

            if follow_up_count > previous_follow_up_count:
                new_tasks = follow_up_count - previous_follow_up_count

                yield send_event(
                    "progress",
                    stage="Follow-up Research",
                    message=f"{new_tasks} additional research task(s) prepared."
                )

                previous_follow_up_count = follow_up_count

            # 8. Report writing
            if state.get("report") and not report_event_sent:
                yield send_event(
                    "progress",
                    stage="Report Writer",
                    message="Research report generated."
                )
                report_event_sent = True

            # 9. Report auditing
            if state.get("report_audit") and not audit_event_sent:
                yield send_event(
                    "progress",
                    stage="Report Auditor",
                    message="Report quality audit completed."
                )
                audit_event_sent = True

        if final_state is None:
            raise RuntimeError("Research workflow returned no final state.")

        # Persist the completed research run.
        run_id = persistence_service.save_research_run(
            question,
            final_state,
        )

        ordered_results = final_state.get("ordered_results", [])
        fact_check_results = final_state.get("fact_check_results", [])

        fact_check_summary = {
            "total_claims": len(fact_check_results),
            "supported": sum(
                1 for item in fact_check_results
                if item.verdict == "supported"
            ),
            "contradicted": sum(
                1 for item in fact_check_results
                if item.verdict == "contradicted"
            ),
            "insufficient": sum(
                1 for item in fact_check_results
                if item.verdict == "insufficient"
            ),
        }

        result = {
            "success": True,
            "research_run_id": run_id,
            "research_plan": to_dict(final_state["plan"]),
            "worker_results": [
                to_dict(worker) for worker in ordered_results
            ],
            "research_summary": final_state.get("summary"),
            "evidence_analysis": to_dict(
                final_state.get("evidence_analysis")
            ),
            "fact_check_results": [
                to_dict(item) for item in fact_check_results
            ],
            "fact_check_summary": fact_check_summary,
            "coverage_review": to_dict(
                final_state.get("coverage_review")
            ),
            "follow_up_round": final_state.get("follow_up_round", 0),
            "follow_up_tasks": [
                to_dict(task)
                for task in final_state.get("follow_up_tasks", [])
            ],
            "report": to_dict(final_state.get("report")),
            "report_audit": to_dict(final_state.get("report_audit")),
        }

        yield send_event(
            "complete",
            result=result,
        )

    except Exception as exc:
        print("[API] Streaming research workflow failed:", exc)

        yield send_event(
            "error",
            message=str(exc),
        )

@app.post("/api/research/jobs")
async def create_research_job(request: ResearchQuestionRequest):
    try:
        job_id = await asyncio.to_thread(
            job_manager.submit_job,
            request.question,
        )

        return {
            "success": True,
            "job_id": job_id,
            "status": "queued",
            "message": "Research job submitted successfully.",
        }

    except Exception as exc:
        print(f"[API] Failed to submit research job: {exc}")

        raise HTTPException(
            status_code=500,
            detail="Could not submit research job.",
        )


@app.get("/api/research/jobs/{job_id}")
async def get_research_job(job_id: str):
    job = await asyncio.to_thread(
        job_manager.get_job,
        job_id,
    )

    if job is None:
        raise HTTPException(
            status_code=404,
            detail="Research job not found.",
        )

    return {
        "success": True,
        "job": job,
    }


@app.get("/api/research/jobs")
async def list_research_jobs(limit: int = 20, offset: int = 0):
    jobs = await asyncio.to_thread(
        job_manager.list_jobs,
        limit,
        offset,
    )

    return {
        "success": True,
        "count": len(jobs),
        "items": jobs,
    }

@app.post("/api/research/run/stream")
async def run_research_stream(request: ResearchQuestionRequest):
    return StreamingResponse(
        research_event_stream(request.question),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )

@app.post("/api/research/run")
async def run_complete_research(request: ResearchQuestionRequest):

    try:
        # Execute the research workflow.
        result = await asyncio.to_thread(
            research_graph.invoke,
            {
                "question": request.question,
                "worker_results": [],
            },
            {
                "max_concurrency": 3,
            },
        )

        # Save the complete result to PostgreSQL.
        run_id = await asyncio.to_thread(
            persistence_service.save_research_run,
            request.question,
            result,
        )

        return {
            "success": True,

            "research_run_id": run_id,

            "research_plan": result["plan"].model_dump(),

            "worker_results": [
                worker.model_dump()
                for worker in result["ordered_results"]
            ],

            "research_summary": result["summary"],

            "evidence_analysis": (
                result["evidence_analysis"].model_dump()
            ),

            "fact_check_results": [
                claim.model_dump()
                for claim in result["fact_check_results"]
            ],

            "fact_check_summary": {
                "total_claims": len(result["fact_check_results"]),

                "supported": sum(
                    claim.verdict == "supported"
                    for claim in result["fact_check_results"]
                ),

                "contradicted": sum(
                    claim.verdict == "contradicted"
                    for claim in result["fact_check_results"]
                ),

                "insufficient": sum(
                    claim.verdict == "insufficient"
                    for claim in result["fact_check_results"]
                ),
            },
            "coverage_review": (
                result["coverage_review"].model_dump()
                if result.get("coverage_review")
                else None
            ),

            "follow_up_round": result.get("follow_up_round", 0),

            "follow_up_tasks": [
                task.model_dump()
                for task in result.get("follow_up_tasks", [])
            ],
            "report": result.get("report"),
            "report_audit": result.get("report_audit"),
        }

    except LLMServiceError:
        raise HTTPException(
            status_code=502,
            detail="LLM provider request failed.",
        )

    except Exception as exc:
        print(f"[API] Research workflow or persistence failed: {exc}")

        raise HTTPException(
            status_code=500,
            detail="Research workflow or database persistence failed.",
        )


@app.get("/api/db/health")
async def database_health():

    is_connected = await asyncio.to_thread(
        check_database_connection
    )

    if not is_connected:
        raise HTTPException(
            status_code=503,
            detail="PostgreSQL database is unavailable.",
        )

    return {
        "success": True,
        "database": "PostgreSQL",
        "status": "connected",
    }

@app.get("/api/research/history")
async def list_research_history(limit: int = 20, offset: int = 0):

    if limit < 1 or limit > 100:
        return {
            "success": False,
            "error": "Limit must be between 1 and 100."
        }

    if offset < 0:
        return {
            "success": False,
            "error": "Offset cannot be negative."
        }

    def fetch_runs():
        db = SessionLocal()

        try:
            runs = db.scalars(
                select(ResearchRun)
                .order_by(ResearchRun.created_at.desc())
                .offset(offset)
                .limit(limit)
            ).all()

            return {
                "success": True,
                "count": len(runs),
                "items": [
                    {
                        "id": run.id,
                        "title": run.research_title,
                        "question": run.research_question,
                        "status": run.status,
                        "created_at": run.created_at.isoformat(),
                    }
                    for run in runs
                ],
            }

        finally:
            db.close()

    return await asyncio.to_thread(fetch_runs)


@app.get("/api/research/history/{run_id}")
async def get_research_history(run_id: int):

    def fetch_run():

        db = SessionLocal()

        try:
            run = db.scalar(
                select(ResearchRun).where(
                    ResearchRun.id == run_id
                )
            )

            if run is None:
                return None

            tasks = db.scalars(
                select(ResearchTaskRecord).where(
                    ResearchTaskRecord.run_id == run_id
                )
            ).all()

            sources = db.scalars(
                select(ResearchSourceRecord).where(
                    ResearchSourceRecord.run_id == run_id
                )
            ).all()

            claims = db.scalars(
                select(EvidenceClaimRecord).where(
                    EvidenceClaimRecord.run_id == run_id
                )
            ).all()

            fact_checks = db.scalars(
                select(FactCheckRecord).where(
                    FactCheckRecord.run_id == run_id
                )
            ).all()

            analysis = db.scalar(
                select(EvidenceAnalysisRecord).where(
                    EvidenceAnalysisRecord.run_id == run_id
                )
            )
            report_record = db.scalar(
                select(ResearchReportRecord).where(
                    ResearchReportRecord.run_id == run_id
                )
            )

            return {
                "research_run": {
                    "id": run.id,
                    "question": run.research_question,
                    "title": run.research_title,
                    "status": run.status,
                    "created_at": run.created_at.isoformat(),
                    "research_plan": run.research_plan,
                    "summary": run.summary,
                },

                "tasks": [
                    {
                        "task_id": task.task_id,
                        "topic": task.topic,
                        "status": task.status,
                        "error": task.error,
                    }
                    for task in tasks
                ],

                "sources": [
                    {
                        "source_id": source.source_id,
                        "title": source.title,
                        "url": source.url,
                        "content_source": source.content_source,
                    }
                    for source in sources
                ],

                "claims": [
                    {
                        "claim_id": claim.claim_id,
                        "claim_text": claim.claim_text,
                        "source_id": claim.source_id,
                        "supporting_passage": claim.supporting_passage,
                    }
                    for claim in claims
                ],

                "fact_checks": [
                    {
                        "claim_id": check.claim_id,
                        "verdict": check.verdict,
                        "rationale": check.rationale,
                        "confidence": check.confidence,
                    }
                    for check in fact_checks
                ],

                "evidence_analysis": (
                    {
                        "overview": analysis.overview,
                        "key_findings": analysis.key_findings,
                        "evidence_gaps": analysis.evidence_gaps,
                        "source_quality_notes": (
                            analysis.source_quality_notes
                        ),
                        "claims_reviewed": analysis.claims_reviewed,
                    }
                    if analysis else None
                ),
                "report": (
                    report_record.report_data
                    if report_record else None
                ),

                "report_audit": (
                    report_record.audit_data
                    if report_record else None
                ),
            }

        finally:
            db.close()

    try:
        result = await asyncio.to_thread(fetch_run)

        if result is None:
            raise HTTPException(
                status_code=404,
                detail="Research run not found.",
            )

        return result

    except HTTPException:
        raise

    except Exception as exc:
        print(f"[API] History retrieval failed: {exc}")

        raise HTTPException(
            status_code=500,
            detail="Could not retrieve research history.",
        )
