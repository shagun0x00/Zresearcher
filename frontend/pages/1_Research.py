
import sys
import time
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[2]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from frontend.components.sidebar import render_sidebar
from frontend.components.research_form import render_research_form
from frontend.components.report_view import render_report
from frontend.components.source_view import render_sources
from frontend.components.evidence_view import render_evidence_analysis
from frontend.components.fact_check_view import render_fact_checks
from frontend.components.coverage_view import render_coverage_review
from frontend.components.research_summary import render_research_summary
from frontend.components.download_report import render_report_download

from frontend.services.api_service import api_service


st.set_page_config(
    page_title="New Research",
    page_icon="🔍",
    layout="wide",
)

render_sidebar()

st.title("Research Workspace")


def display_research_results(result):
    st.divider()
    st.header("Research Results")

    summary = (
        result.get("research_summary")
        or result.get("summary")
        or {}
    )

    worker_results = (
        result.get("worker_results")
        or result.get("ordered_results")
        or []
    )

    render_research_summary(summary, worker_results)

    st.divider()

    render_evidence_analysis(
        result.get("evidence_analysis")
    )

    st.divider()

    render_fact_checks(
        result.get("fact_check_results", [])
    )

    st.divider()

    render_coverage_review(
        result.get("coverage_review")
    )

    st.divider()

    render_report(
        result.get("report"),
        result.get("report_audit"),
    )

    st.divider()

    render_sources(worker_results)

    st.divider()

    render_report_download(result.get("report"))


def monitor_research_job(job_id):
    st.subheader("Live Research Activity")

    status_placeholder = st.empty()
    progress_placeholder = st.empty()
    activity_placeholder = st.empty()

    try:
        while True:
            job = api_service.get_research_job(job_id)

            status = job.get("status", "unknown")
            events = job.get("progress_events", [])

            if status == "completed":
                progress_placeholder.progress(
                    1.0,
                    text="Research completed.",
                )

                status_placeholder.success(
                    "Research execution completed successfully."
                )

                with activity_placeholder.container():
                    st.markdown("#### Research workflow")

                    for event in events:
                        st.markdown(
                            f"**{event.get('stage', 'Research')}** "
                            f"— {event.get('message', '')}"
                        )

                result = job.get("result")

                if result:
                    st.session_state["latest_research"] = result

                st.session_state.pop("active_research_job", None)
                return

            if status == "failed":
                status_placeholder.error(
                    f"Research failed: {job.get('error') or 'Unknown error'}"
                )

                with activity_placeholder.container():
                    st.markdown("#### Research workflow")

                    for event in events:
                        st.markdown(
                            f"**{event.get('stage', 'Research')}** "
                            f"— {event.get('message', '')}"
                        )

                st.session_state.pop("active_research_job", None)
                return

            status_placeholder.info(
                f"Research status: {status} | "
                f"Current stage: {job.get('current_stage', 'Starting')}"
            )

            progress_value = min(len(events) / 10, 0.90)

            progress_placeholder.progress(
                progress_value,
                text="Research workflow is running...",
            )

            with activity_placeholder.container():
                st.markdown("#### Research workflow")

                if events:
                    for event in events:
                        st.markdown(
                            f"**{event.get('stage', 'Research')}** "
                            f"— {event.get('message', '')}"
                        )
                else:
                    st.write("Waiting for research activity...")

            time.sleep(2)

    except RuntimeError as error:
        st.error(str(error))
        st.info(
            "The research job may still be running in the backend. "
            "Its ID has been retained so monitoring can be resumed."
        )


# Research submission form
question = render_research_form()

if question:
    try:
        submission = api_service.submit_research_job(question)

        job_id = submission["job_id"]

        st.session_state["active_research_job"] = job_id
        st.session_state.pop("latest_research", None)

        st.success(f"Research job submitted. Job ID: {job_id}")

    except RuntimeError as error:
        st.error(str(error))


# Allow previously submitted jobs to be reopened.
st.divider()
st.subheader("Recent Research Jobs")

try:
    recent_jobs = api_service.list_research_jobs(limit=20)

    if recent_jobs:
        job_labels = {
            job["job_id"]: (
                f'{job["research_question"][:75]} '
                f'| {job["status"]} '
                f'| {job["job_id"][:8]}'
            )
            for job in recent_jobs
        }

        selected_job_id = st.selectbox(
            "Select a previous research job",
            options=list(job_labels.keys()),
            format_func=lambda job_id: job_labels[job_id],
        )

        if st.button("Open Selected Job"):
            selected_job = api_service.get_research_job(
                selected_job_id
            )

            if selected_job["status"] in ("queued", "running"):
                st.session_state["active_research_job"] = selected_job_id
                st.session_state.pop("latest_research", None)
                st.rerun()

            elif selected_job["status"] == "completed":
                st.session_state["latest_research"] = (
                    selected_job.get("result")
                )
                st.session_state.pop("active_research_job", None)
                st.rerun()

            else:
                st.error(
                    selected_job.get("error")
                    or "This research job failed."
                )

    else:
        st.info("No research jobs found yet.")

except RuntimeError as error:
    st.warning(f"Could not load recent jobs: {error}")


# Resume monitoring an active job.
active_job_id = st.session_state.get("active_research_job")

if active_job_id:
    st.divider()
    st.info(f"Monitoring research job: {active_job_id}")

    monitor_research_job(active_job_id)


# Display the latest completed research.
result = st.session_state.get("latest_research")

if result:
    display_research_results(result)
