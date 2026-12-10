import streamlit as st

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from frontend.components.sidebar import render_sidebar
from frontend.components.research_form import render_research_form
from frontend.components.progress import render_research_progress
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

question = render_research_form()

if question:
    st.session_state.pop("latest_research", None)

    st.subheader("Live Research Activity")

    status_placeholder = st.empty()
    loading_placeholder = st.empty()
    activity_placeholder = st.empty()

    events = []

    with status_placeholder.container():
        st.info("Research is running. Agents are processing your request.")

    with loading_placeholder.container():
        st.progress(0, text="Initializing research workflow...")

    def update_progress(event):
        events.append(event)

        # Event-based progress indicator.
        progress_value = min(len(events) / 9, 0.95)

        with loading_placeholder.container():
            st.progress(
                progress_value,
                text="Research workflow is running..."
            )

        with activity_placeholder.container():
            st.markdown("#### Research workflow")

            for item in events:
                st.markdown(
                    f"**{item['stage']}** — {item['message']}"
                )

    try:
        # Keep an active spinner visible during the entire API request.
        with st.spinner("Research agents are working. Please wait..."):
            result = api_service.run_research_stream(
                question,
                update_progress,
            )

        st.session_state["latest_research"] = result

        with loading_placeholder.container():
            st.progress(1.0, text="Research completed.")

        status_placeholder.success(
            "Research execution completed successfully."
        )

        with activity_placeholder.container():
            st.markdown("#### Research workflow")

            for item in events:
                st.markdown(
                    f"**{item['stage']}** — {item['message']}"
                )

    except RuntimeError as error:
        status_placeholder.empty()
        loading_placeholder.empty()
        st.error(str(error))
result = st.session_state.get("latest_research")

if result:

    st.divider()

    st.header("Research Results")

    summary = result.get("summary", {})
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