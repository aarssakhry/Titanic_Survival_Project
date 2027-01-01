"""Feature engineering shared by training and inference."""

from __future__ import annotations

import pandas as pd

from .config import (
    CATEGORICAL_FEATURES,
    MODEL_FEATURES,
    NUMERICAL_FEATURES,
    RAW_FEATURES,
    SEX_ENCODING,
)


class FeatureError(ValueError):
    """Raised when a frame cannot be converted into model features."""


def build_feature_frame(raw: pd.DataFrame) -> pd.DataFrame:
    """Convert raw passenger fields into the exact frame the pipeline expects.

    Parameters
    ----------
    raw:
        A frame containing ``Pclass, Sex, Age, Fare, SibSp, Parch, Embarked``.
        ``Sex`` uses the strings ``"male"`` / ``"female"`` (case-insensitive).
        Missing ``Age``, ``Fare`` or ``Embarked`` values are allowed and are
        handled by the fitted preprocessing pipeline.

    Returns
    -------
    pandas.DataFrame
        Columns in ``MODEL_FEATURES`` order, with ``Sex`` encoded as
        male=1/female=0 and ``FamilySize = SibSp + Parch + 1``.
    """

    if not isinstance(raw, pd.DataFrame):
        raise FeatureError("Passenger data must be a pandas DataFrame.")

    missing = [column for column in RAW_FEATURES if column not in raw.columns]
    if missing:
        raise FeatureError("Missing required column(s): " + ", ".join(missing))

    frame = raw.copy()

    sex = frame["Sex"].astype("string").str.strip().str.lower()
    encoded_sex = sex.map(SEX_ENCODING)
    if encoded_sex.isna().any():
        unknown = sorted(sex[encoded_sex.isna()].dropna().unique().tolist())
        detail = ", ".join(repr(value) for value in unknown) if unknown else "missing value"
        raise FeatureError(f"Sex must be 'male' or 'female' (found {detail}).")
    frame["Sex"] = encoded_sex.astype(float)

    for column in ("SibSp", "Parch"):
        frame[column] = pd.to_numeric(frame[column], errors="coerce")
    if frame["SibSp"].isna().any() or frame["Parch"].isna().any():
        raise FeatureError("SibSp and Parch must be numeric with no missing values.")

    # Numeric fields stay numeric so that genuine blanks become NaN and are
    # handled by the pipeline's imputers. Invalid text is rejected upstream by
    # the validation layer.
    for column in ("Pclass", "Age", "Fare"):
        frame[column] = pd.to_numeric(frame[column], errors="coerce")

    frame["FamilySize"] = frame["SibSp"] + frame["Parch"] + 1

    engineered = frame[MODEL_FEATURES].copy()
    # Defensive contract check: the preprocessor expects these exact columns.
    expected = set(NUMERICAL_FEATURES + ["Sex"] + CATEGORICAL_FEATURES)
    if set(engineered.columns) != expected:  # pragma: no cover - config guard
        raise FeatureError("Feature configuration is inconsistent.")
    return engineered
