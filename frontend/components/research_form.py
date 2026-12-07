import streamlit as st


def render_research_form():

    st.subheader("Start New Research")

    with st.form("research_form"):

        question = st.text_area(
            "Research Question",
            placeholder=(
                "Example: Analyze the global electric "
                "vehicle market, its growth drivers, "
                "challenges, and future outlook."
            ),
            height=150,
        )

        submitted = st.form_submit_button(
            "Start Research",
            type="primary",
            use_container_width=True,
        )

    if submitted:
        if not question.strip():
            st.error("Enter a research question.")
            return None

        return question.strip()

    return None