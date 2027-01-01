"""Streamlit-aware runtime helpers (cached artifact loading)."""

from __future__ import annotations

from typing import Any

import streamlit as st

from .artifacts import ArtifactError, load_bundle, version_warning
from .config import BUNDLE_PATH


@st.cache_resource(show_spinner=False)
def _load_cached_bundle(bundle_path: str) -> dict[str, Any]:
    return load_bundle(bundle_path)


def get_bundle() -> dict[str, Any]:
    """Return the validated, cached model bundle for the current app run."""

    return _load_cached_bundle(str(BUNDLE_PATH))


def get_version_warning(bundle: dict[str, Any]) -> str | None:
    return version_warning(bundle)


__all__ = ["ArtifactError", "get_bundle", "get_version_warning"]
