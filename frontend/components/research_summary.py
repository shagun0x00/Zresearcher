import streamlit as st


def render_research_summary(summary, worker_results):

    st.subheader("Research Execution Summary")

    summary = summary or {}
    worker_results = worker_results or []

    total = summary.get("total_tasks", len(worker_results))
    complete = summary.get(
        "complete",
        sum(1 for item in worker_results
            if item.get("status") == "complete"),
    )
    partial = summary.get(
        "partial",
        sum(1 for item in worker_results
            if item.get("status") == "partial"),
    )
    failed = summary.get(
        "failed",
        sum(1 for item in worker_results
            if item.get("status") == "failed"),
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Tasks", total)
    col2.metric("Complete", complete)
    col3.metric("Partial", partial)
    col4.metric("Failed", failed)

    st.divider()

    for worker in worker_results:

        with st.expander(
            f"Task {worker.get('task_id')} — "
            f"{worker.get('task_topic', 'Research Task')}"
        ):

            st.write("Status:", worker.get("status", "unknown"))

            st.write(
                "Sources:",
                len(worker.get("sources", [])),
            )

            st.write(
                "Claims:",
                len(worker.get("claims", [])),
            )

            if worker.get("error"):
                st.error(worker["error"])