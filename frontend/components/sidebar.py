
from pathlib import Path

import streamlit as st


THEMES = {
    "dark": {
        "bg": "#111318",
        "surface": "#191c23",
        "surface_2": "#222630",
        "surface_hover": "#292e39",
        "border": "#2d333f",
        "text": "#e8eaf0",
        "muted": "#929aaa",
        "accent": "#7895ff",
        "accent_hover": "#91a7ff",
        "success": "#42bd8a",
        "danger": "#ef7777",
        "color_scheme": "dark",
    },
    "light": {
        "bg": "#f5f6f8",
        "surface": "#ffffff",
        "surface_2": "#f0f2f5",
        "surface_hover": "#e9edf3",
        "border": "#e2e6ec",
        "text": "#202631",
        "muted": "#737d8c",
        "accent": "#4263eb",
        "accent_hover": "#3451ca",
        "success": "#16845b",
        "danger": "#d14c4c",
        "color_scheme": "light",
    },
}


def load_global_styles(theme):
    css_path = (
        Path(__file__).resolve().parents[1]
        / "styles"
        / "style.css"
    )

    if not css_path.exists():
        return

    css = css_path.read_text(encoding="utf-8")

    variables = THEMES[theme]

    theme_css = ":root {\n"

    for key, value in variables.items():
        theme_css += f"    --{key.replace('_', '-')}: {value};\n"

    theme_css += "}\n"

    st.markdown(
        f"<style>{theme_css}\n{css}</style>",
        unsafe_allow_html=True,
    )


def render_sidebar():
    # Dark mode is the default for new sessions.
    if "zresearch_dark_mode" not in st.session_state:
        st.session_state["zresearch_dark_mode"] = True

    with st.sidebar:
        st.markdown(
            """
            <div style="padding: 0.3rem 0 1rem 0;">
                <div style="
                    font-size: 1.2rem;
                    font-weight: 750;
                    letter-spacing: -0.045em;
                    color: var(--text);
                ">
                    ZResearch
                </div>
                <div style="
                    font-size: 0.75rem;
                    color: var(--muted);
                    margin-top: 0.3rem;
                ">
                    Autonomous Research Platform
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.divider()

        st.caption("WORKSPACE")

        st.page_link(
            "app.py",
            label="Overview",
            icon=":material/dashboard:",
        )

        st.page_link(
            "pages/1_Research.py",
            label="New Research",
            icon=":material/add_circle_outline:",
        )

        st.page_link(
            "pages/2_Research_History.py",
            label="Research History",
            icon=":material/history:",
        )

        st.divider()

        st.caption("APPEARANCE")

        st.toggle(
            "Dark mode",
            key="zresearch_dark_mode",
            help="Switch between light and dark appearance.",
        )

        selected_theme = (
            "dark"
            if st.session_state["zresearch_dark_mode"]
            else "light"
        )

        load_global_styles(selected_theme)

        st.divider()

        st.markdown(
            """
            <div style="
                padding: 0.7rem 0;
                font-size: 0.72rem;
                line-height: 1.7;
                color: var(--muted);
            ">
                RESEARCH ENGINE<br>
                LangGraph · FastAPI · PostgreSQL
            </div>
            """,
            unsafe_allow_html=True,
        )
