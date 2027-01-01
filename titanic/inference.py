"""Prediction helper for a single passenger."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from .config import MODEL_NAMES, RAW_FEATURES
from .features import build_feature_frame
from .validation import validate_passenger_frame

SURVIVED_LABEL = "Survived"
NOT_SURVIVED_LABEL = "Did not survive"
DECISION_THRESHOLD = 0.5


def _positive_probabilities(pipeline: Any, features: pd.DataFrame) -> np.ndarray:
    """Return P(Survived = 1) for every row, independent of class ordering."""

    classifier = pipeline.named_steps["model"]
    classes = [int(value) for value in classifier.classes_]
    positive_index = classes.index(1)
    return np.asarray(pipeline.predict_proba(features), dtype=float)[:, positive_index]


def predict_passenger(bundle: dict[str, Any], passenger: dict[str, Any]) -> dict[str, Any]:
    """Predict survival for one passenger with every bundled model.

    Parameters
    ----------
    bundle:
        A validated model bundle from :func:`titanic.artifacts.load_bundle`.
    passenger:
        Raw fields keyed by the names in ``RAW_FEATURES``. ``Sex`` may be
        ``"male"`` / ``"female"``; ``Pclass`` may be ``1``, ``2`` or ``3``.

    Raises
    ------
    ValueError
        If the passenger data fails validation.
    """

    raw_frame = pd.DataFrame([{column: passenger.get(column) for column in RAW_FEATURES}])
    validation = validate_passenger_frame(raw_frame, max_rows=1)
    if not validation.is_valid or validation.frame is None:
        details = "; ".join(
            f"{issue.column}: {issue.message}" for issue in validation.issues
        )
        raise ValueError(details or "Invalid passenger details.")

    clean_frame = validation.frame.copy()
    clean_row = clean_frame.iloc[0].to_dict()
    clean_row["Pclass"] = int(clean_row["Pclass"])
    clean_row["SibSp"] = int(clean_row["SibSp"])
    clean_row["Parch"] = int(clean_row["Parch"])
    clean_row["FamilySize"] = clean_row["SibSp"] + clean_row["Parch"] + 1
    clean_row["Embarked"] = str(clean_row["Embarked"])
    clean_row["Sex"] = str(clean_row["Sex"])

    features = build_feature_frame(clean_frame)

    model_results: dict[str, dict[str, Any]] = {}
    for name in MODEL_NAMES:
        probability = float(_positive_probabilities(bundle["models"][name], features)[0])
        survived = probability >= DECISION_THRESHOLD
        model_results[name] = {
            "survival_probability": probability,
            "will_survive": survived,
            "prediction": 1 if survived else 0,
            "label": SURVIVED_LABEL if survived else NOT_SURVIVED_LABEL,
        }

    labels = {result["label"] for result in model_results.values()}
    agree = len(labels) == 1
    recommended_model = bundle["recommended_model"]

    return {
        "models": model_results,
        "recommended_model": recommended_model,
        "recommended": model_results[recommended_model],
        "agree": agree,
        "survival_probability": float(
            model_results[recommended_model]["survival_probability"]
        ),
        "will_survive": bool(model_results[recommended_model]["will_survive"]),
        "label": model_results[recommended_model]["label"],
        "submitted": clean_row,
    }


__all__ = [
    "DECISION_THRESHOLD",
    "NOT_SURVIVED_LABEL",
    "SURVIVED_LABEL",
    "predict_passenger",
]
