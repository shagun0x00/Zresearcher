import streamlit as st


def render_fact_checks(fact_checks):

    st.subheader("Fact-Checking Results")

    if not fact_checks:
        st.warning("No fact-check results available.")
        return

    supported = sum(
        1 for item in fact_checks
        if item.get("verdict") == "supported"
    )

    contradicted = sum(
        1 for item in fact_checks
        if item.get("verdict") == "contradicted"
    )

    insufficient = sum(
        1 for item in fact_checks
        if item.get("verdict") == "insufficient"
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Supported", supported)
    col2.metric("Contradicted", contradicted)
    col3.metric("Insufficient", insufficient)

    for item in fact_checks:

        verdict = item.get("verdict", "unknown")

        with st.expander(
            f"{verdict.upper()} — "
            f"{item.get('claim_id', 'Unknown Claim')}"
        ):

            st.write(item.get("claim_text", ""))

            st.write("**Rationale:**")
            st.write(item.get("rationale", ""))

            st.write(
                f"Confidence: {item.get('confidence', 0)}"
            )

            st.caption(
                "An LLM-based assessment is not independent "
                "proof that a claim is true."
            )