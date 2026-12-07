import streamlit as st


def render_research_progress():

    st.subheader("Research Execution")

    stages = [
        "Research Planner",
        "Research Workers",
        "Evidence Analyst",
        "Fact Checker",
        "Coverage Reviewer",
        "Report Writer",
        "Report Auditor",
    ]

    for index, stage in enumerate(stages, start=1):
        st.write(f"{index}. {stage}")