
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

from sqlalchemy import select

from app.db.database import SessionLocal
from app.db.models import (
    ResearchRun,
    ResearchTaskRecord,
    ResearchSourceRecord,
    EvidenceClaimRecord,
    FactCheckRecord,
    EvidenceAnalysisRecord,
    ResearchReportRecord,  # NEW: report model
)


class PersistenceService:

    @staticmethod
    def _to_dict(value):
        """Convert Pydantic models or dictionaries into dictionaries."""
        if value is None:
            return {}

        if isinstance(value, dict):
            return value

        if hasattr(value, "model_dump"):
            return value.model_dump(mode="json")

        raise TypeError(
            f"Unsupported data type: {type(value).__name__}"
        )

    def save_research_run(self, question: str, result: dict) -> int:
        db = SessionLocal()

        try:
            # -------------------------------------------------
            # 1. EXTRACT WORKFLOW DATA
            # -------------------------------------------------

            research_plan = self._to_dict(
                result.get("research_plan") or result.get("plan")
            )

            worker_results = [
                self._to_dict(worker)
                for worker in (
                    result.get("worker_results")
                    or result.get("ordered_results")
                    or []
                )
            ]

            worker_by_task = {
                int(worker["task_id"]): worker
                for worker in worker_results
            }

            evidence_analysis = result.get("evidence_analysis")

            if evidence_analysis is not None:
                evidence_analysis = self._to_dict(evidence_analysis)

            fact_check_results = [
                self._to_dict(item)
                for item in result.get("fact_check_results", [])
            ]

            # NEW: Extract report and audit data.
            report_data = self._to_dict(result.get("report"))
            audit_data = self._to_dict(result.get("report_audit"))

            # -------------------------------------------------
            # 2. COLLECT INITIAL AND FOLLOW-UP TASKS
            # -------------------------------------------------

            all_tasks = {}

            for task_data in research_plan.get("tasks", []):
                task_data = self._to_dict(task_data)
                task_id = int(task_data["task_id"])
                all_tasks[task_id] = task_data

            for task_data in result.get("all_follow_up_tasks", []):
                task_data = self._to_dict(task_data)
                task_id = int(task_data["task_id"])
                all_tasks[task_id] = task_data

            worker_task_ids = {
                int(worker["task_id"])
                for worker in worker_results
            }

            missing_tasks = worker_task_ids - set(all_tasks.keys())

            if missing_tasks:
                raise ValueError(
                    "Some worker tasks have no corresponding task "
                    "definitions. Missing task IDs: "
                    f"{sorted(missing_tasks)}. "
                    "Check all_follow_up_tasks in research_graph.py."
                )

            print(
                "[DATABASE] Initial tasks:",
                len(research_plan.get("tasks", []))
            )
            print(
                "[DATABASE] Follow-up tasks:",
                len(result.get("all_follow_up_tasks", []))
            )
            print(
                "[DATABASE] Total tasks to save:",
                len(all_tasks)
            )

            # -------------------------------------------------
            # 3. INSERT RESEARCH RUN
            # -------------------------------------------------

            run = ResearchRun(
                research_question=question,
                research_title=research_plan.get(
                    "research_title",
                    "Untitled Research"
                ),
                status="completed",
                research_plan=research_plan,
                summary=result.get("summary", {}),
            )

            db.add(run)
            db.flush()

            run_id = run.id

            # -------------------------------------------------
            # 4. INSERT ALL TASKS BEFORE SOURCES
            # -------------------------------------------------

            task_records = []

            for task_id, task_data in sorted(all_tasks.items()):
                worker = worker_by_task.get(task_id, {})

                task_records.append(
                    ResearchTaskRecord(
                        run_id=run_id,
                        task_id=task_id,
                        topic=task_data["topic"],
                        description=task_data["description"],
                        priority=task_data["priority"],
                        expected_output=task_data["expected_output"],
                        status=worker.get("status", "pending"),
                        error=worker.get("error"),
                    )
                )

            if not task_records:
                raise ValueError(
                    "No research tasks were found to persist."
                )

            db.add_all(task_records)
            db.flush()

            saved_task_ids = set(
                db.execute(
                    select(ResearchTaskRecord.task_id).where(
                        ResearchTaskRecord.run_id == run_id
                    )
                ).scalars().all()
            )

            expected_task_ids = set(all_tasks.keys())

            if saved_task_ids != expected_task_ids:
                raise ValueError(
                    "Task persistence verification failed. "
                    f"Expected: {sorted(expected_task_ids)}, "
                    f"Found: {sorted(saved_task_ids)}"
                )

            print(
                "[DATABASE] Persisted task IDs:",
                sorted(saved_task_ids)
            )

            # -------------------------------------------------
            # 5. INSERT SOURCES
            # -------------------------------------------------

            source_records = []

            for worker in worker_results:
                task_id = int(worker["task_id"])

                for source_data in worker.get("sources", []):
                    source_data = self._to_dict(source_data)

                    source_records.append(
                        ResearchSourceRecord(
                            run_id=run_id,
                            task_id=task_id,
                            source_id=source_data["source_id"],
                            title=source_data["title"],
                            url=source_data["url"],
                            snippet=source_data.get("snippet", ""),
                            content=source_data.get("content", ""),
                            content_source=source_data.get(
                                "content_source",
                                "search_snippet"
                            ),
                            published_date=source_data.get(
                                "published_date"
                            ),
                            retrieved_at=source_data.get("retrieved_at"),
                        )
                    )

            db.add_all(source_records)
            db.flush()

            # -------------------------------------------------
            # 6. INSERT EVIDENCE CLAIMS
            # -------------------------------------------------

            claim_records = []

            for worker in worker_results:
                for claim_data in worker.get("claims", []):
                    claim_data = self._to_dict(claim_data)

                    claim_records.append(
                        EvidenceClaimRecord(
                            run_id=run_id,
                            claim_id=claim_data["claim_id"],
                            claim_text=claim_data["claim_text"],
                            source_id=claim_data["source_id"],
                            supporting_passage=claim_data[
                                "supporting_passage"
                            ],
                        )
                    )

            db.add_all(claim_records)
            db.flush()

            # -------------------------------------------------
            # 7. INSERT FACT-CHECK RESULTS
            # -------------------------------------------------

            fact_check_records = []

            for check_data in fact_check_results:
                fact_check_records.append(
                    FactCheckRecord(
                        run_id=run_id,
                        claim_id=check_data["claim_id"],
                        verdict=check_data["verdict"],
                        rationale=check_data["rationale"],
                        confidence=check_data["confidence"],
                        verification_method=check_data.get(
                            "verification_method",
                            "llm_evidence_assessment"
                        ),
                    )
                )

            db.add_all(fact_check_records)
            db.flush()

            # -------------------------------------------------
            # 8. INSERT EVIDENCE ANALYSIS
            # -------------------------------------------------

            if evidence_analysis:
                analysis_record = EvidenceAnalysisRecord(
                    run_id=run_id,
                    overview=evidence_analysis["overview"],
                    key_findings=evidence_analysis.get(
                        "key_findings", []
                    ),
                    evidence_gaps=evidence_analysis.get(
                        "evidence_gaps", []
                    ),
                    source_quality_notes=evidence_analysis.get(
                        "source_quality_notes", []
                    ),
                    claims_reviewed=evidence_analysis.get(
                        "claims_reviewed", 0
                    ),
                )

                db.add(analysis_record)

            # -------------------------------------------------
            # 9. INSERT RESEARCH REPORT AND AUDIT (NEW)
            # -------------------------------------------------

            if report_data:
                report_record = ResearchReportRecord(
                    run_id=run_id,
                    report_data=report_data,
                    audit_data=audit_data,
                )

                db.add(report_record)

            # -------------------------------------------------
            # 10. COMMIT TRANSACTION
            # -------------------------------------------------

            db.commit()

            print(
                f"[DATABASE] Research run {run_id} saved successfully."
            )
            print(
                f"[DATABASE] Total tasks saved: {len(saved_task_ids)}"
            )

            if report_data:
                print("[DATABASE] Research report and audit saved.")

            return run_id

        except Exception as error:
            db.rollback()

            print(
                f"[DATABASE] Failed to save research run: {error}"
            )

            raise

        finally:
            db.close()


persistence_service = PersistenceService()

persistence_service = PersistenceService()
