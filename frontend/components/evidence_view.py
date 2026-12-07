import streamlit as st


def render_evidence_analysis(analysis):

    st.subheader("Evidence Analysis")

    if not analysis:
        st.warning("Evidence analysis is unavailable.")
        return

    st.write(analysis.get("overview", ""))

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Claims Reviewed",
            analysis.get("claims_reviewed", 0),
        )

    with col2:
        st.metric(
            "Evidence Gaps",
            len(analysis.get("evidence_gaps", [])),
        )

    with st.expander("Key Findings"):
        for finding in analysis.get("key_findings", []):
            st.write(f"- {finding}")

    with st.expander("Evidence Gaps"):
        for gap in analysis.get("evidence_gaps", []):
            st.write(f"- {gap}")

    with st.expander("Source Quality Notes"):
        for note in analysis.get("source_quality_notes", []):
            st.write(f"- {note}")