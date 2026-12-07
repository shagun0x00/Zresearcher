import streamlit as st
from components.sidebar import render_sidebar
from services.api_service import api_service

st.set_page_config(
    page_title="Autonomous AI Research Team",
    page_icon="🔬",
    layout="wide",
)

render_sidebar()

st.title("Autonomous AI Research Team")

st.write(
    "An AI-powered research platform that coordinates "
    "multiple agents to investigate questions, analyze "
    "evidence, fact-check claims, and generate reports."
)

st.divider()

st.subheader("System Status")

status, details = api_service.check_backend()

col1, col2 = st.columns(2)

with col1:
    if status:
        st.success("FastAPI Backend: Connected")
    else:
        st.error("FastAPI Backend: Disconnected")

with col2:
    st.info("Research Engine: LangGraph Multi-Agent Workflow")

st.divider()

st.subheader("Research Workflow")

st.markdown("""
1. **Research Planning** — Generate research tasks.
2. **Parallel Research** — Collect sources and evidence.
3. **Evidence Analysis** — Analyze collected information.
4. **Fact Checking** — Assess individual claims.
5. **Coverage Review** — Identify missing information.
6. **Report Generation** — Produce the final research report.
7. **Report Auditing** — Review report quality.
""")

st.divider()

st.info(
    "Navigate to New Research to start an investigation."
)