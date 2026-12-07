import streamlit as st


def render_sources(worker_results):

    st.subheader("Research Sources")

    if not worker_results:
        st.info("No research sources available.")
        return

    for worker in worker_results:

        with st.expander(
            f"Task {worker.get('task_id')} — "
            f"{worker.get('task_topic', 'Research Task')}"
        ):

            sources = worker.get("sources", [])

            if not sources:
                st.warning("No sources found for this task.")
                continue

            for source in sources:
                st.markdown(
                    f"**{source.get('title', 'Untitled Source')}**"
                )

                url = source.get("url", "")
                if url:
                    st.markdown(f"[Open Source]({url})")

                st.caption(
                    f"Content type: "
                    f"{source.get('content_source', 'unknown')}"
                )

                st.write(source.get("snippet", ""))

                st.divider()