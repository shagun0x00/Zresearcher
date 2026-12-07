import streamlit as st


def render_report(report, audit=None):

    if not report:
        st.warning("No research report available.")
        return

    st.divider()

    st.header(report.get("title", "Research Report"))

    st.subheader("Executive Summary")
    st.write(report.get("executive_summary", ""))

    st.subheader("Introduction")
    st.write(report.get("introduction", ""))

    st.subheader("Methodology")
    st.write(report.get("methodology", ""))

    st.subheader("Research Findings")

    for section in report.get("sections", []):
        st.markdown(f"### {section.get('heading', '')}")
        st.write(section.get("content", ""))

        claim_ids = section.get("claim_ids", [])
        if claim_ids:
            st.caption("Claim IDs: " + ", ".join(claim_ids))

    st.subheader("Conclusion")
    st.write(report.get("conclusion", ""))

    st.subheader("Limitations")

    for limitation in report.get("limitations", []):
        st.write(f"- {limitation}")

    st.subheader("Unresolved Questions")

    for question in report.get("unresolved_questions", []):
        st.write(f"- {question}")

    st.subheader("References")

    for reference in report.get("references", []):
        st.write(f"- {reference}")

    if audit:
        st.divider()
        st.subheader("Report Audit")

        score = audit.get("quality_score", 0)
        st.metric("Report Quality Score", f"{score}/100")

        if audit.get("is_acceptable"):
            st.success("Report passed the audit.")
        else:
            st.warning("Report requires further review.")

        st.write(audit.get("audit_summary", ""))

        for issue in audit.get("issues", []):
            st.write(
                f"**{issue.get('severity', '').upper()}** — "
                f"{issue.get('issue', '')}"
            )
            st.caption(issue.get("recommendation", ""))