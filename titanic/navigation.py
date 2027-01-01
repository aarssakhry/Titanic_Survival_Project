"""Page registry built on Streamlit's native multipage navigation."""

from __future__ import annotations

from collections import OrderedDict

import streamlit as st

_PAGES: OrderedDict[str, st.Page] = OrderedDict()


def build_pages() -> OrderedDict[str, st.Page]:
    """Create (once per session) the navigation pages for the app."""

    if _PAGES:
        return _PAGES

    from views import about, batch, home, insights, predict

    _PAGES.update(
        {
            "home": st.Page(
                home.render,
                title="Overview",
                icon=":material/home:",
                url_path="overview",
                default=True,
            ),
            "predict": st.Page(
                predict.render,
                title="Predict",
                icon=":material/person_search:",
                url_path="predict",
            ),
            "batch": st.Page(
                batch.render,
                title="Batch Predict",
                icon=":material/upload_file:",
                url_path="batch",
            ),
            "insights": st.Page(
                insights.render,
                title="Model Insights",
                icon=":material/monitoring:",
                url_path="insights",
            ),
            "about": st.Page(
                about.render,
                title="About & Data",
                icon=":material/info:",
                url_path="about",
            ),
        }
    )
    return _PAGES


def page(key: str) -> st.Page:
    """Look up a registered page object (used for page links and switching)."""

    if not _PAGES:
        build_pages()
    return _PAGES[key]


def switch_to(key: str) -> None:
    """Navigate to a page by registry key."""

    st.switch_page(page(key))


__all__ = ["build_pages", "page", "switch_to"]
