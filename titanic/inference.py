"""Prediction helpers for single passengers and batch manifests."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from .config import MODEL_NAMES, MODEL_SLUGS, RAW_FEATURES
from .features import build_feature_frame
from .validation import ValidationIssue, validate_passenger_frame

SURVIVED_LABEL = "Survived"
NOT_SURVIVED_LABEL = "Did not survive"
DECISION_THRESHOLD = 0.5


def _positive_probabilities(pipeline: Any, features: pd.DataFrame) -> np.ndarray:
    """Return P(Survived = 1) for every row, independent of class ordering."""

    classifier = pipeline.named_steps["model"]
    classes = [int(value) for value in classifier.classes_]
    positive_index = classes.index(1)
    return np.asarray(pipeline.predict_proba(features), dtype=float)[:, positive_index]


def _labels_from_probabilities(probabilities: np.ndarray) -> np.ndarray:
    return np.where(probabilities >= DECISION_THRESHOLD, SURVIVED_LABEL, NOT_SURVIVED_LABEL)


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

    clean_row = validation.frame.iloc[0].to_dict()
    clean_frame = validation.frame.copy()
    clean_frame["Pclass"] = clean_frame["Pclass"].astype(int)
    clean_frame["SibSp"] = clean_frame["SibSp"].astype(int)
    clean_frame["Parch"] = clean_frame["Parch"].astype(int)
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


def predict_batch(bundle: dict[str, Any], clean_raw: pd.DataFrame) -> pd.DataFrame:
    """Predict survival for a validated frame of raw passenger fields.

    Returns a frame aligned with ``clean_raw.index`` containing probabilities
    (0-1) and readable labels for both models, plus the recommended outcome.
    """

    features = build_feature_frame(clean_raw)
    results = pd.DataFrame(index=clean_raw.index)

    probabilities_by_model: dict[str, np.ndarray] = {}
    labels_by_model: dict[str, np.ndarray] = {}

    for name in MODEL_NAMES:
        slug = MODEL_SLUGS[name]
        probabilities = _positive_probabilities(bundle["models"][name], features)
        labels = _labels_from_probabilities(probabilities)
        probabilities_by_model[name] = probabilities
        labels_by_model[name] = labels
        results[f"{slug}_survival_probability"] = np.round(probabilities, 4)
        results[f"{slug}_prediction"] = labels

    recommended_model = bundle["recommended_model"]
    recommended_slug = MODEL_SLUGS[recommended_model]
    results["recommended_model"] = recommended_model
    results["recommended_prediction"] = labels_by_model[recommended_model]
    results["models_agree"] = labels_by_model["Logistic Regression"] == labels_by_model["Random Forest"]

    return results


def batch_output_columns(bundle: dict[str, Any]) -> dict[str, str]:
    """Readable descriptions of the columns appended by :func:`predict_batch`."""

    recommended = bundle["recommended_model"]
    return {
        "lr_survival_probability": "Logistic Regression survival probability (0-1)",
        "lr_prediction": "Logistic Regression prediction",
        "rf_survival_probability": "Random Forest survival probability (0-1)",
        "rf_prediction": "Random Forest prediction",
        "recommended_model": f"Recommended model ({recommended})",
        "recommended_prediction": "Recommended prediction",
        "models_agree": "Both models agree",
    }


__all__ = [
    "DECISION_THRESHOLD",
    "NOT_SURVIVED_LABEL",
    "SURVIVED_LABEL",
    "ValidationIssue",
    "batch_output_columns",
    "predict_batch",
    "predict_passenger",
]
