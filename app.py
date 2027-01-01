"""Titanic Survival Predictor - Streamlit entry point.

Run with:
    streamlit run app.py

The app loads a single validated model bundle from ``artifacts/`` and never
trains models itself. Run ``python titanic_group_project.py`` first to create
or refresh that bundle.
"""

from __future__ import annotations

import streamlit as st

from titanic.components import (
    footer_html,
    render_html,
    setup_error_html,
    sidebar_status_html,
)
from titanic.config import APP_NAME, ASSETS_DIR
from titanic.navigation import build_pages
from titanic.runtime import ArtifactError, get_bundle, get_version_warning
from titanic.theme import inject_theme

st.set_page_config(
    page_title=APP_NAME,
    page_icon="🚢",
    layout="wide",
    initial_sidebar_state="auto",
)

inject_theme()

# ---------------------------------------------------------------------------
# Load the model bundle before building navigation. If training has not run
# yet, show a branded setup screen with the exact commands instead of a
# traceback.
# ---------------------------------------------------------------------------
try:
    bundle = get_bundle()
except ArtifactError as exc:
    render_html(setup_error_html(str(exc)))
    st.stop()
except Exception as exc:  # pragma: no cover - defensive guard for the UI
    render_html(
        setup_error_html(
            "Unexpected error while loading the model bundle: "
            f"{type(exc).__name__}: {exc}"
        )
    )
    st.stop()

pages = build_pages()

st.logo(
    str(ASSETS_DIR / "logo.svg"),
    size="large",
    icon_image=str(ASSETS_DIR / "mark.svg"),
)

navigation = st.navigation(list(pages.values()), position="sidebar", expanded=True)

with st.sidebar:
    render_html(sidebar_status_html(bundle))

navigation.run()

version_message = get_version_warning(bundle)
if version_message:
    st.warning(version_message)

render_html(footer_html())
