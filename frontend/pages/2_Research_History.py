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

run_id = st.number_input(
    "Research Run ID",
    min_value=1,
    step=1,
)

if st.button("Retrieve Research", type="primary"):

    try:
        result = api_service.get_research_history(
            int(run_id)
        )

        st.session_state["selected_history"] = result

    except RuntimeError as error:
        st.error(str(error))


history = st.session_state.get("selected_history")

if history:

    st.divider()

    st.subheader("Stored Research")

    st.json(history)

    report = history.get("report")

    if report:
        render_report(report)
        render_report_download(report)