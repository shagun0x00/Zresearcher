import json
import streamlit as st


def render_report_download(report):

    if not report:
        return

    report_json = json.dumps(
        report,
        indent=4,
        ensure_ascii=False,
    )

    st.download_button(
        label="Download Report (JSON)",
        data=report_json,
        file_name="research_report.json",
        mime="application/json",
        use_container_width=True,
    )

    markdown_content = []

    markdown_content.append(
        f"# {report.get('title', 'Research Report')}"
    )

    markdown_content.append("## Executive Summary")
    markdown_content.append(
        report.get("executive_summary", "")
    )

    markdown_content.append("## Introduction")
    markdown_content.append(
        report.get("introduction", "")
    )

    markdown_content.append("## Methodology")
    markdown_content.append(
        report.get("methodology", "")
    )

    markdown_content.append("## Research Findings")

    for section in report.get("sections", []):
        markdown_content.append(
            f"### {section.get('heading', '')}"
        )

        markdown_content.append(
            section.get("content", "")
        )

        claim_ids = section.get("claim_ids", [])

        if claim_ids:
            markdown_content.append(
                "**Claim IDs:** " + ", ".join(claim_ids)
            )

    markdown_content.append("## Conclusion")
    markdown_content.append(report.get("conclusion", ""))

    markdown_content.append("## Limitations")

    for limitation in report.get("limitations", []):
        markdown_content.append(f"- {limitation}")

    markdown_content.append("## Unresolved Questions")

    for question in report.get("unresolved_questions", []):
        markdown_content.append(f"- {question}")

    markdown_content.append("## References")

    for reference in report.get("references", []):
        markdown_content.append(f"- {reference}")

    markdown_text = "\n\n".join(markdown_content)

    st.download_button(
        label="Download Report (Markdown)",
        data=markdown_text,
        file_name="research_report.md",
        mime="text/markdown",
        use_container_width=True,
    )