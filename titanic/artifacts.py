"""Loading and validating the single model bundle used by the app."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import joblib

from .config import BUNDLE_PATH, MODEL_FEATURES, MODEL_NAMES, SCHEMA_VERSION

REQUIRED_KEYS = (
    "schema_version",
    "models",
    "recommended_model",
    "metrics",
    "dataset",
    "training",
    "model_features",
)


class ArtifactError(RuntimeError):
    """Raised when the model bundle is missing, corrupt, or incompatible."""


def load_bundle(path: str | Path = BUNDLE_PATH) -> dict[str, Any]:
    """Load and validate the trained model bundle.

    Raises a user-actionable :class:`ArtifactError` instead of leaking raw
    unpickling or KeyError tracebacks into the UI.
    """

    bundle_path = Path(path)
    if not bundle_path.exists():
        raise ArtifactError(
            f"No trained model bundle was found at {bundle_path}. "
            "Run 'python titanic_group_project.py' from the project folder to create it."
        )

    try:
        bundle = joblib.load(bundle_path)
    except Exception as exc:  # pragma: no cover - depends on corrupt files
        raise ArtifactError(
            "The model bundle could not be loaded. It may be corrupt or was saved with "
            "an incompatible library version. Retrain it with 'python titanic_group_project.py'."
        ) from exc

    if not isinstance(bundle, dict):
        raise ArtifactError("The model bundle has an unexpected format. Please retrain the models.")

    missing_keys = [key for key in REQUIRED_KEYS if key not in bundle]
    if missing_keys:
        raise ArtifactError(
            "The model bundle is missing required information ("
            + ", ".join(missing_keys)
            + "). Please retrain the models."
        )

    if bundle["schema_version"] != SCHEMA_VERSION:
        raise ArtifactError(
            "The model bundle was created with a different schema version. "
            "Please retrain it with 'python titanic_group_project.py'."
        )

    if list(bundle["model_features"]) != MODEL_FEATURES:
        raise ArtifactError(
            "The app and the saved bundle expect different input features. "
            "Please retrain the models with 'python titanic_group_project.py'."
        )

    models = bundle["models"]
    if not isinstance(models, dict):
        raise ArtifactError("The model bundle does not contain usable models. Please retrain.")

    for name in MODEL_NAMES:
        if name not in models:
            raise ArtifactError(f"The bundle is missing the {name} model. Please retrain.")
        pipeline = models[name]
        classifier = getattr(pipeline, "named_steps", {}).get("model")
        if classifier is None or not hasattr(classifier, "predict_proba"):
            raise ArtifactError(
                f"The {name} entry is not a fitted prediction pipeline. Please retrain."
            )

    if bundle["recommended_model"] not in MODEL_NAMES:
        raise ArtifactError("The bundle's recommended model is not recognised. Please retrain.")

    metrics = bundle.get("metrics")
    if not isinstance(metrics, dict):
        raise ArtifactError("The model bundle's evaluation data is incomplete. Please retrain.")

    metric_sections = ("test", "cv", "confusion_matrix", "roc_curve", "best_params", "drivers")
    for name in MODEL_NAMES:
        model_metrics = metrics.get(name)
        if not isinstance(model_metrics, dict) or any(
            section not in model_metrics for section in metric_sections
        ):
            raise ArtifactError(
                f"The model bundle's evaluation data for {name} is incomplete. Please retrain."
            )

    dataset = bundle.get("dataset")
    dataset_keys = (
        "rows",
        "survived",
        "not_survived",
        "survival_rate",
        "train_rows",
        "test_rows",
        "survival_by_sex",
        "survival_by_class",
        "age_summary",
        "fare_summary",
    )
    if not isinstance(dataset, dict) or any(key not in dataset for key in dataset_keys):
        raise ArtifactError("The model bundle's dataset summary is incomplete. Please retrain.")

    if not isinstance(bundle.get("training"), dict):
        raise ArtifactError("The model bundle's training metadata is missing. Please retrain.")

    return bundle


def version_warning(bundle: dict[str, Any]) -> str | None:
    """Warn when the runtime library versions differ from training versions."""

    training = bundle.get("training", {})
    saved = training.get("library_versions", {})
    try:
        import pandas as pd
        import sklearn
    except Exception:  # pragma: no cover - imports are always available in app
        return None

    runtime = {"scikit-learn": sklearn.__version__, "pandas": pd.__version__}
    mismatches = [
        f"{library} (bundle {saved.get(library)}, runtime {current})"
        for library, current in runtime.items()
        if saved.get(library) and saved.get(library) != current
    ]
    if mismatches:
        return (
            "Library versions differ from those used during training: "
            + ", ".join(mismatches)
            + ". Predictions should still work, but retraining is recommended for exact parity."
        )
    return None
