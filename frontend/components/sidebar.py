import streamlit as st


def render_sidebar():

    with st.sidebar:
        st.title("Autonomous AI Research Team")

        st.caption("Multi-Agent Research Platform")

        st.divider()

        st.markdown("### Navigation")
        st.page_link(
            "app.py",
            label="Dashboard",
            icon="🏠",
        )

        st.page_link(
            "pages/1_Research.py",
            label="New Research",
            icon="🔍",
        )

        st.page_link(
            "pages/2_Research_History.py",
            label="Research History",
            icon="📚",
        )

        st.divider()

        st.caption("Powered by LangGraph and FastAPI")