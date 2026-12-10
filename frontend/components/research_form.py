
import streamlit as st


def render_research_form():
    st.markdown(
        """
        <div style="margin-bottom: 1.3rem;">
            <div style="
                color: #315efb;
                font-size: 0.72rem;
                font-weight: 700;
                letter-spacing: 0.12em;
                margin-bottom: 0.45rem;
            ">
                RESEARCH WORKSPACE
            </div>
            <div style="
                color: #202631;
                font-size: 1.8rem;
                font-weight: 700;
                letter-spacing: -0.045em;
            ">
                Start a new investigation
            </div>
            <div style="
                color: #737d8c;
                font-size: 0.94rem;
                margin-top: 0.45rem;
            ">
                Define your research question. The research team
                will plan, investigate, verify, and prepare a report.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.form("research_form"):
        question = st.text_area(
            "Research question",
            placeholder=(
                "Example: Analyze the global electric vehicle "
                "market, including market size, regional growth, "
                "key competitors, challenges, and future outlook."
            ),
            height=145,
            label_visibility="visible",
        )

        submitted = st.form_submit_button(
            "Start investigation  →",
            type="primary",
            use_container_width=True,
        )

    if submitted:
        if not question.strip():
            st.error("Enter a research question before submitting.")
            return None

        if len(question.strip()) < 15:
            st.error("Provide a more detailed research question.")
            return None

        return question.strip()

    return None
