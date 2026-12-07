
import streamlit as st
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from frontend.components.sidebar import render_sidebar
from frontend.components.report_view import render_report
from frontend.components.download_report import render_report_download
from frontend.services.api_service import api_service


st.set_page_config(
    page_title="Research History",
    page_icon="📚",
    layout="wide",
)

render_sidebar()

st.title("Research History")
st.caption("Browse previously completed research stored in PostgreSQL.")

# --------------------------------------------------
# Previous Researches
# --------------------------------------------------

st.subheader("Previous Researches")

col1, col2 = st.columns([1, 5])

with col1:
    if st.button("Refresh History"):
        st.session_state.pop("selected_history", None)
        st.rerun()

try:
    history_data = api_service.list_research_history(
        limit=20,
        offset=0,
    )

    research_items = history_data.get("items", [])

    if not research_items:
        st.info("No previous research runs found.")

    for item in research_items:

        with st.container(border=True):

            st.markdown(
                f"### {item.get('title') or 'Untitled Research'}"
            )

            st.write(item.get("question", "No research question available."))

            info_col1, info_col2, info_col3 = st.columns(3)

            info_col1.caption(f"Run ID: {item['id']}")
            info_col2.caption(f"Status: {item['status']}")
            info_col3.caption(f"Created: {item['created_at']}")

            if st.button(
                "View Research",
                key=f"view_research_{item['id']}",
                type="primary",
            ):
                try:
                    result = api_service.get_research_history(
                        item["id"]
                    )

                    st.session_state["selected_history"] = result

                except RuntimeError as error:
                    st.error(str(error))

except RuntimeError as error:
    st.error(str(error))


# --------------------------------------------------
# Existing Manual Run ID Lookup
# --------------------------------------------------

st.divider()
st.subheader("Find Research by Run ID")

run_id = st.number_input(
    "Research Run ID",
    min_value=1,
    step=1,
    key="manual_run_id",
)

if st.button("Retrieve Research by ID"):

    try:
        result = api_service.get_research_history(
            int(run_id)
        )

        st.session_state["selected_history"] = result

    except RuntimeError as error:
        st.error(str(error))


# --------------------------------------------------
# Display Selected Research
# --------------------------------------------------

history = st.session_state.get("selected_history")

if history:

    st.divider()
    st.subheader("Stored Research")

    research_run = history.get("research_run", {})

    st.markdown(
        f"### {research_run.get('title', 'Research Report')}"
    )

    st.caption(
        f"Run ID: {research_run.get('id', 'Unknown')}"
    )

    report = history.get("report")

    if report:
        render_report(report)
        render_report_download(report)
    else:
        st.warning("No saved report is available for this research run.")

    with st.expander("View Complete Stored Research Data"):
        st.json(history)
