# app/services/job_manager.py

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from uuid import uuid4
import json

from sqlalchemy import select

from app.db.database import SessionLocal
from app.db.models import ResearchJob
from app.workflows.research_graph import research_graph
from app.services.persistence_service import persistence_service


class JobManager:

    def __init__(self):
        self.executor = ThreadPoolExecutor(
            max_workers=2,
            thread_name_prefix="research-job",
        )

    @staticmethod
    def _now():
        return datetime.now(timezone.utc)

    @staticmethod
    def _to_dict(value):
        """Convert Pydantic models and nested objects into JSON-safe data."""

        if value is None:
            return None

        if hasattr(value, "model_dump"):
            return JobManager._to_dict(value.model_dump(mode="json"))

        if isinstance(value, dict):
            return {
                str(key): JobManager._to_dict(item)
                for key, item in value.items()
            }

        if isinstance(value, (list, tuple)):
            return [JobManager._to_dict(item) for item in value]

        if isinstance(value, datetime):
            return value.isoformat()

        return value

    @staticmethod
    def _signature(value):
        return json.dumps(
            JobManager._to_dict(value),
            sort_keys=True,
            default=str,
        )

    def _update_job(self, job_id, **updates):
        db = SessionLocal()

        try:
            job = db.execute(
                select(ResearchJob).where(
                    ResearchJob.job_id == job_id
                )
            ).scalar_one_or_none()

            if job is None:
                raise ValueError(f"Research job not found: {job_id}")

            for key, value in updates.items():
                setattr(job, key, value)

            db.commit()

        except Exception:
            db.rollback()
            raise

        finally:
            db.close()

    def _add_progress(self, job_id, stage, message):
        db = SessionLocal()

        try:
            job = db.execute(
                select(ResearchJob).where(
                    ResearchJob.job_id == job_id
                )
            ).scalar_one_or_none()

            if job is None:
                raise ValueError(f"Research job not found: {job_id}")

            events = list(job.progress_events or [])

            events.append({
                "stage": stage,
                "message": message,
                "timestamp": self._now().isoformat(),
            })

            job.progress_events = events
            job.current_stage = stage

            db.commit()

        except Exception:
            db.rollback()
            raise

        finally:
            db.close()

    def submit_job(self, question):
        job_id = str(uuid4())

        db = SessionLocal()

        try:
            job = ResearchJob(
                job_id=job_id,
                research_question=question,
                status="queued",
                current_stage="Queued",
                progress_events=[],
            )

            db.add(job)
            db.commit()

        except Exception:
            db.rollback()
            raise

        finally:
            db.close()

        try:
            self.executor.submit(
                self._run_job,
                job_id,
                question,
            )

        except Exception as exc:
            self._update_job(
                job_id,
                status="failed",
                error=str(exc),
                completed_at=self._now(),
            )
            raise

        return job_id

    def _run_job(self, job_id, question):

        try:
            self._update_job(
                job_id,
                status="running",
                started_at=self._now(),
                current_stage="Research Planner",
            )

            self._add_progress(
                job_id,
                "Research",
                "Research execution started.",
            )

            initial_state = {
                "question": question,
                "worker_results": [],
                "all_follow_up_tasks": [],
            }

            final_state = None

            planner_sent = False
            previous_worker_count = 0
            previous_aggregation = None
            previous_analysis = None
            previous_fact_check = None
            previous_coverage = None
            previous_follow_up_count = 0
            report_sent = False
            audit_sent = False

            for state in research_graph.stream(
                initial_state,
                config={"max_concurrency": 3},
                stream_mode="values",
            ):

                final_state = state

                # 1. Research Planner
                if state.get("plan") and not planner_sent:
                    self._add_progress(
                        job_id,
                        "Research Planner",
                        "Research plan created successfully.",
                    )
                    planner_sent = True

                # 2. Research Workers
                worker_results = state.get("worker_results", [])
                worker_count = len(worker_results)

                if worker_count > previous_worker_count:
                    self._add_progress(
                        job_id,
                        "Research Workers",
                        f"{worker_count} research task result(s) received.",
                    )

                    previous_worker_count = worker_count

                # 3. Evidence Collection
                ordered_results = state.get("ordered_results")

                if ordered_results is not None:
                    signature = self._signature(ordered_results)

                    if signature != previous_aggregation:
                        self._add_progress(
                            job_id,
                            "Evidence Collection",
                            "Research results have been organized.",
                        )

                        previous_aggregation = signature

                # 4. Evidence Analyst
                analysis = state.get("evidence_analysis")

                if analysis is not None:
                    signature = self._signature(analysis)

                    if signature != previous_analysis:
                        self._add_progress(
                            job_id,
                            "Evidence Analyst",
                            "Evidence analysis completed.",
                        )

                        previous_analysis = signature

                # 5. Fact Checker
                fact_checks = state.get("fact_check_results")

                if fact_checks is not None:
                    signature = self._signature(fact_checks)

                    if signature != previous_fact_check:
                        self._add_progress(
                            job_id,
                            "Fact Checker",
                            "Evidence-based claim review completed.",
                        )

                        previous_fact_check = signature

                # 6. Coverage Reviewer
                coverage = state.get("coverage_review")

                if coverage is not None:
                    signature = self._signature(coverage)

                    if signature != previous_coverage:
                        self._add_progress(
                            job_id,
                            "Coverage Reviewer",
                            "Research coverage review completed.",
                        )

                        previous_coverage = signature

                # 7. Follow-up Research
                follow_up_tasks = state.get(
                    "all_follow_up_tasks",
                    [],
                )

                follow_up_count = len(follow_up_tasks)

                if follow_up_count > previous_follow_up_count:
                    new_tasks = (
                        follow_up_count - previous_follow_up_count
                    )

                    self._add_progress(
                        job_id,
                        "Follow-up Research",
                        f"{new_tasks} additional research task(s) prepared.",
                    )

                    previous_follow_up_count = follow_up_count

                # 8. Report Writer
                if state.get("report") and not report_sent:
                    self._add_progress(
                        job_id,
                        "Report Writer",
                        "Research report generated.",
                    )

                    report_sent = True

                # 9. Report Auditor
                if state.get("report_audit") and not audit_sent:
                    self._add_progress(
                        job_id,
                        "Report Auditor",
                        "Report quality audit completed.",
                    )

                    audit_sent = True

            if final_state is None:
                raise RuntimeError(
                    "Research workflow returned no final state."
                )

            # Save the completed research in the existing database tables.
            run_id = persistence_service.save_research_run(
                question,
                final_state,
            )

            fact_checks = final_state.get(
                "fact_check_results",
                [],
            )

            result = {
                "success": True,
                "research_run_id": run_id,

                "research_plan": self._to_dict(
                    final_state.get("plan")
                ),

                "worker_results": self._to_dict(
                    final_state.get("ordered_results", [])
                ),

                "research_summary": self._to_dict(
                    final_state.get("summary")
                ),

                "evidence_analysis": self._to_dict(
                    final_state.get("evidence_analysis")
                ),

                "fact_check_results": self._to_dict(
                    fact_checks
                ),

                "fact_check_summary": {
                    "total_claims": len(fact_checks),
                    "supported": sum(
                        1 for item in fact_checks
                        if item.verdict == "supported"
                    ),
                    "contradicted": sum(
                        1 for item in fact_checks
                        if item.verdict == "contradicted"
                    ),
                    "insufficient": sum(
                        1 for item in fact_checks
                        if item.verdict == "insufficient"
                    ),
                },

                "coverage_review": self._to_dict(
                    final_state.get("coverage_review")
                ),

                "follow_up_round": final_state.get(
                    "follow_up_round",
                    0,
                ),

                "follow_up_tasks": self._to_dict(
                    final_state.get("follow_up_tasks", [])
                ),

                "report": self._to_dict(
                    final_state.get("report")
                ),

                "report_audit": self._to_dict(
                    final_state.get("report_audit")
                ),
            }

            # Store final result and mark the job completed.
            self._update_job(
                job_id,
                status="completed",
                current_stage="Completed",
                research_run_id=run_id,
                result=result,
                completed_at=self._now(),
            )

            self._add_progress(
                job_id,
                "Completed",
                "Research execution and database persistence completed.",
            )

            print(
                f"[JOB MANAGER] Research job {job_id} completed."
            )

        except Exception as exc:

            print(
                f"[JOB MANAGER] Research job {job_id} failed: {exc}"
            )

            try:
                self._update_job(
                    job_id,
                    status="failed",
                    error=str(exc),
                    current_stage="Failed",
                    completed_at=self._now(),
                )

                self._add_progress(
                    job_id,
                    "Failed",
                    "Research execution encountered an error.",
                )

            except Exception as update_error:
                print(
                    f"[JOB MANAGER] Could not update failed job: "
                    f"{update_error}"
                )

    def get_job(self, job_id):
        db = SessionLocal()

        try:
            job = db.execute(
                select(ResearchJob).where(
                    ResearchJob.job_id == job_id
                )
            ).scalar_one_or_none()

            if job is None:
                return None

            return {
                "job_id": job.job_id,
                "research_question": job.research_question,
                "status": job.status,
                "current_stage": job.current_stage,
                "progress_events": job.progress_events or [],
                "result": job.result,
                "research_run_id": job.research_run_id,
                "error": job.error,
                "created_at": self._to_dict(job.created_at),
                "started_at": self._to_dict(job.started_at),
                "completed_at": self._to_dict(job.completed_at),
            }

        finally:
            db.close()

    def list_jobs(self, limit=20, offset=0):
        db = SessionLocal()

        try:
            jobs = db.execute(
                select(ResearchJob)
                .order_by(ResearchJob.created_at.desc())
                .limit(min(max(limit, 1), 100))
                .offset(max(offset, 0))
            ).scalars().all()

            return [
                {
                    "job_id": job.job_id,
                    "research_question": job.research_question,
                    "status": job.status,
                    "current_stage": job.current_stage,
                    "research_run_id": job.research_run_id,
                    "created_at": self._to_dict(job.created_at),
                    "started_at": self._to_dict(job.started_at),
                    "completed_at": self._to_dict(job.completed_at),
                }
                for job in jobs
            ]

        finally:
            db.close()

job_manager = JobManager()