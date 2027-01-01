"""Reusable HTML/SVG building blocks for the prediction page."""

from __future__ import annotations

from html import escape
from typing import Any

import streamlit as st


def render_html(markup: str) -> None:
    """Render trusted component HTML, including inline SVG icons.

    ``st.html`` sanitises its input with DOMPurify, which strips inline
    ``<svg>`` elements. ``st.markdown(..., unsafe_allow_html=True)`` keeps
    them. Blank lines are removed and indentation is trimmed so the markup is
    treated as one continuous raw-HTML block by the Markdown parser.

    Never pass untrusted input to this helper. All call sites use component
    builders that escape or control their inputs.
    """

    lines = [line.strip() for line in markup.strip().splitlines() if line.strip()]
    st.markdown("\n".join(lines), unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Inline line icons (original, minimal 24px stroke icons)
# ---------------------------------------------------------------------------
_ICON_PATHS: dict[str, str] = {
    "info": '<circle cx="12" cy="12" r="9"/><path d="M12 11v5.2"/><path d="M12 7.6v.2"/>',
    "check": '<circle cx="12" cy="12" r="9"/><path d="m8 12.2 2.7 2.7 5.3-5.5"/>',
    "waves": (
        '<path d="M3 8.5c1.5 0 2.2-1 3.8-1s2.2 1 3.7 1 2.2-1 3.8-1 2.2 1 3.7 1 2.3-1 3.8-1"/>'
        '<path d="M3 13c1.5 0 2.2-1 3.8-1s2.2 1 3.7 1 2.2-1 3.8-1 2.2 1 3.7 1 2.3-1 3.8-1"/>'
        '<path d="M3 17.5c1.5 0 2.2-1 3.8-1s2.2 1 3.7 1 2.2-1 3.8-1 2.2 1 3.7 1 2.3-1 3.8-1"/>'
    ),
    "split": (
        '<path d="M4 8h4.2c1.4 0 2.7.7 3.5 1.9l.6.9"/>'
        '<path d="M4 16h4.2c1.4 0 2.7-.7 3.5-1.9l.6-.9"/>'
        '<path d="m14.8 7 3 3-3 3"/><path d="m14.8 11 3 3-3 3"/>'
    ),
    "users": (
        '<path d="M15.5 20v-1.4a4 4 0 0 0-4-4H6.5a4 4 0 0 0-4 4V20"/>'
        '<circle cx="9" cy="7" r="3.4"/>'
        '<path d="M21.5 20v-1.4a4 4 0 0 0-3-3.85"/><path d="M15.5 3.7a3.4 3.4 0 0 1 0 6.6"/>'
    ),
    "sparkles": (
        '<path d="M11 4.2 12.7 8.8 17.3 10.5 12.7 12.2 11 16.8 9.3 12.2 4.7 10.5 9.3 8.8 11 4.2Z"/>'
        '<path d="m18.2 14.2.8 2.1 2.1.8-2.1.8-.8 2.1-.8-2.1-2.1-.8 2.1-.8.8-2.1Z"/>'
    ),
}


def icon(name: str, size: int = 20) -> str:
    """Return an inline SVG icon using ``currentColor``."""

    paths = _ICON_PATHS.get(name, _ICON_PATHS["info"])
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" '
        f'fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" '
        f'stroke-linejoin="round" aria-hidden="true" focusable="false">{paths}</svg>'
    )


def brand_mark_svg() -> str:
    """Small currentColor compass mark used in the footer."""

    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" aria-hidden="true">'
        '<circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="1.5" opacity=".75"/>'
        '<path d="M12 3.4 14.3 9.7 20.6 12l-6.3 2.3L12 20.6 9.7 14.3 3.4 12l6.3-2.3L12 3.4Z" fill="currentColor"/>'
        '<path d="M12 3.4 14.3 9.7 20.6 12l-6.3 2.3L12 20.6V3.4Z" fill="currentColor" opacity=".55"/>'
        '<circle cx="12" cy="12" r="1.6" fill="#071C33"/>'
        "</svg>"
    )


# ---------------------------------------------------------------------------
# HTML builders
# ---------------------------------------------------------------------------
def page_header(kicker: str, title: str, subtitle: str) -> str:
    return (
        '<div class="page-head">'
        f'<div class="eyebrow">{escape(kicker)}</div>'
        f'<div class="page-title" role="heading" aria-level="1">{escape(title)}</div>'
        f'<p class="page-sub">{escape(subtitle)}</p>'
        "</div>"
    )


def section_head(kicker: str, title: str, lead: str = "", *, compact: bool = False) -> str:
    lead_html = f'<p class="section-lead">{escape(lead)}</p>' if lead else ""
    return (
        f'<div class="section-head{" compact" if compact else ""}">'
        f'<div class="eyebrow">{escape(kicker)}</div>'
        f'<div class="section-title" role="heading" aria-level="2">{escape(title)}</div>'
        f"{lead_html}"
        "</div>"
    )


def callout(title: str, body: str, *, icon_name: str = "info", tone: str = "") -> str:
    """Trusted HTML callout. ``body`` may contain simple markup."""

    return (
        f'<div class="callout {escape(tone)}">'
        f'<div class="callout-icon">{icon(icon_name, 18)}</div>'
        f'<div class="callout-body"><h4>{escape(title)}</h4><p>{body}</p></div>'
        "</div>"
    )


def badge(text: str, tone: str = "gold", icon_name: str | None = None) -> str:
    icon_html = icon(icon_name, 12) if icon_name else ""
    return f'<span class="badge badge-{escape(tone)}">{icon_html}{escape(text)}</span>'


def sidebar_status_html(bundle: dict[str, Any]) -> str:
    recommended = bundle["recommended_model"]
    cv = bundle["metrics"][recommended]["cv"]
    test = bundle["metrics"][recommended]["test"]
    return (
        '<div class="side-status">'
        '<div class="side-status-top">'
        '<span class="side-eyebrow">Recommended model</span>'
        '<span class="side-live"><span class="side-live-dot"></span>Live</span>'
        "</div>"
        f'<div class="side-model">{escape(recommended)}</div>'
        f'<div class="side-row"><span>5-fold CV F1</span><b>{cv["f1_mean"] * 100:.1f}%</b></div>'
        f'<div class="side-row"><span>Test ROC-AUC</span><b>{test["roc_auc"] * 100:.1f}%</b></div>'
        f'<div class="side-row"><span>Test F1</span><b>{test["f1"] * 100:.1f}%</b></div>'
        "</div>"
        '<div class="side-note">Educational project &middot; Predictions describe patterns in '
        "historical data, not certainty about any individual.</div>"
    )


def footer_html() -> str:
    return (
        '<div class="app-footer">'
        f'<div class="footer-brand" style="color:#0F4C81">{brand_mark_svg()}'
        "<span>Titanic Survival Predictor</span></div>"
        '<div class="footer-note">Built with Streamlit &middot; Logistic Regression &amp; Random Forest '
        "&middot; Educational use only &mdash; predictions are historical estimates, not certainty.</div>"
        "</div>"
    )


def setup_error_html(error_message: str) -> str:
    """Branded setup screen shown when the model bundle cannot be loaded."""

    return (
        '<div class="setup-wrap"><div class="setup-card">'
        '<div class="eyebrow light no-line">Titanic Survival Predictor</div>'
        '<div class="setup-title" role="heading" aria-level="1">The ship isn&rsquo;t ready to sail yet.</div>'
        "<p>The app could not load a trained model bundle. Train the two models from the "
        "project folder, then refresh this page.</p>"
        '<code class="setup-code">python titanic_group_project.py\nstreamlit run app.py</code>'
        "<p>Make sure <b>data/train.csv</b> exists first (the Kaggle Titanic training file). "
        "Training writes <b>artifacts/titanic_bundle.joblib</b>, which the app loads.</p>"
        f'<div class="setup-error">{escape(error_message)}</div>'
        "</div></div>"
    )


__all__ = [
    "badge",
    "brand_mark_svg",
    "callout",
    "footer_html",
    "icon",
    "page_header",
    "render_html",
    "section_head",
    "setup_error_html",
    "sidebar_status_html",
]
