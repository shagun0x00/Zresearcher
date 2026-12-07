import streamlit as st


def render_coverage_review(review):

    st.subheader("Research Coverage Review")

    if not review:
        st.warning("Coverage review is unavailable.")
        return

    score = review.get("coverage_score", 0)

    st.metric("Coverage Score", f"{score}/100")

    st.progress(score / 100)

    if review.get("is_sufficient"):
        st.success("Research coverage marked sufficient.")
    else:
        st.warning("Research coverage marked insufficient.")

    st.write(review.get("review_summary", ""))

    with st.expander("Covered Objectives"):
        for objective in review.get("covered_objectives", []):
            st.write(f"- {objective}")

    with st.expander("Missing Objectives"):
        for objective in review.get("missing_objectives", []):
            st.write(f"- {objective}")

    with st.expander("Identified Gaps"):
        for gap in review.get("gaps", []):
            st.markdown(
                f"**{gap.get('gap', '')}** "
                f"({gap.get('importance', '')})"
            )
            st.write(gap.get("reason", ""))
            st.write(
                "Suggested task: "
                + gap.get("suggested_task", "")
            )