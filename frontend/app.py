
import sys
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from frontend.components.sidebar import render_sidebar
from frontend.services.api_service import api_service


st.set_page_config(
    page_title="ZResearch | Overview",
    page_icon="Z",
    layout="wide",
)

render_sidebar()

st.markdown(
    """
    <div style="margin-bottom: 2rem;">
        <div style="
            color: #315efb;
            font-size: 0.72rem;
            font-weight: 700;
            letter-spacing: 0.12em;
            margin-bottom: 0.5rem;
        ">
            RESEARCH INTELLIGENCE
        </div>
        <div style="
            font-size: 2.25rem;
            line-height: 1.15;
            letter-spacing: -0.05em;
            font-weight: 750;
            color: #202631;
        ">
            Research overview
        </div>
        <div style="
            color: #737d8c;
            font-size: 0.96rem;
            margin-top: 0.65rem;
            max-width: 680px;
            line-height: 1.65;
        ">
            An autonomous research environment for structured
            investigation, evidence analysis, claim verification,
            and report generation.
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

status, details = api_service.check_backend()

st.markdown("### System health")

col1, col2 = st.columns(2)

with col1:
    if status:
        st.metric(
            label="API backend",
            value="Connected",
            delta="Operational",
        )
    else:
        st.metric(
            label="API backend",
            value="Offline",
            delta="Connection unavailable",
            delta_color="inverse",
        )

with col2:
    st.metric(
        label="Research architecture",
        value="Multi-agent",
        delta="LangGraph workflow",
        delta_color="off",
    )

st.divider()

st.markdown("### Research pipeline")

st.caption(
    "Each investigation moves through the following processing stages."
)

stages = [
    ("01", "Planning", "Convert the research question into structured tasks."),
    ("02", "Research", "Execute parallel research and collect source material."),
    ("03", "Evidence analysis", "Extract findings and identify evidence gaps."),
    ("04", "Fact checking", "Evaluate individual claims against their evidence."),
    ("05", "Coverage review", "Identify missing objectives and initiate follow-up research."),
    ("06", "Report writing", "Generate a structured research report."),
    ("07", "Quality audit", "Review report completeness and evidence support."),
]

for number, title, description in stages:
    with st.container(border=True):
        col_number, col_content = st.columns([0.65, 9])

        with col_number:
            st.markdown(
                f"""
                <div style="
                    color: #315efb;
                    font-size: 0.88rem;
                    font-weight: 700;
                    padding-top: 0.1rem;
                ">
                    {number}
                </div>
                """,
                unsafe_allow_html=True,
            )

        with col_content:
            st.markdown(f"**{title}**")
            st.caption(description)

st.divider()

st.markdown("### Start working")

st.write(
    "Create a new investigation or review previously generated research."
)

col1, col2 = st.columns(2)

with col1:
    with st.container(border=True):
        st.markdown("**New investigation**")
        st.caption(
            "Submit a research question and launch the research workflow."
        )
        st.page_link(
            "pages/1_Research.py",
            label="Open research workspace",
            icon=":material/add_circle_outline:",
        )

with col2:
    with st.container(border=True):
        st.markdown("**Research archive**")
        st.caption(
            "Browse completed investigations and retrieve previous reports."
        )
        st.page_link(
            "pages/2_Research_History.py",
            label="View research history",
            icon=":material/history:",
        )
