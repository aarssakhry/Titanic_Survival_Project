# -*- coding: utf-8 -*-
"""Train, evaluate and package the Titanic survival models.

Run from the project folder:

    python titanic_group_project.py
    python titanic_group_project.py --data path/to/train.csv

The script trains two complete scikit-learn pipelines (preprocessing +
estimator) with 5-fold cross-validated grid search, evaluates both on a
held-out 20% test set, and writes a single versioned bundle consumed by the
Streamlit app:

    artifacts/titanic_bundle.joblib
    artifacts/metrics.json
    artifacts/model_comparison.csv

Feature contract (shared with the app through ``titanic.features``):
raw inputs ``Pclass, Sex, Age, Fare, SibSp, Parch, Embarked`` are converted to
``Pclass, Sex (male=1/female=0), Age, Fare, FamilySize, Embarked`` before the
pipeline's median/mode imputation, scaling and one-hot encoding.
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import sys
import warnings
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
    roc_curve,
)
from sklearn.model_selection import GridSearchCV, StratifiedKFold, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

# Allow both "python titanic_group_project.py" and "python -m titanic_group_project".
PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from titanic.config import (  # noqa: E402
    ARTIFACTS_DIR,
    BINARY_FEATURES,
    BUNDLE_PATH,
    CATEGORICAL_FEATURES,
    COMPARISON_CSV_PATH,
    CV_FOLDS,
    DATA_PATH,
    METRICS_PATH,
    MODEL_FEATURES,
    MODEL_NAMES,
    NUMERICAL_FEATURES,
    RANDOM_STATE,
    RAW_FEATURES,
    SCHEMA_VERSION,
    SELECTION_METRIC,
    TARGET,
    TEST_SIZE,
    TRANSFORMED_FEATURE_LABELS,
)
from titanic.features import build_feature_frame  # noqa: E402


# ---------------------------------------------------------------------------
# Data loading and feature preparation
# ---------------------------------------------------------------------------
def load_training_data(path: str | Path = DATA_PATH) -> pd.DataFrame:
    """Read and sanity-check the Kaggle Titanic training CSV."""

    data_path = Path(path)
    if not data_path.exists():
        raise FileNotFoundError(
            f"Dataset not found at {data_path}. Download 'train.csv' from the Kaggle "
            "Titanic competition and place it at data/train.csv."
        )

    df = pd.read_csv(data_path)
    required = set(RAW_FEATURES) | {TARGET}
    missing = sorted(required - set(df.columns))
    if missing:
        raise ValueError(
            "The training CSV is missing required column(s): " + ", ".join(missing) + "."
        )
    if df.empty:
        raise ValueError("The training CSV contains no rows.")
    if df[TARGET].isna().any() or not set(df[TARGET].dropna().unique()).issubset({0, 1}):
        raise ValueError("The target column 'Survived' must contain only 0 and 1.")

    unknown_sex = set(df["Sex"].astype(str).str.strip().str.lower().unique()) - {"male", "female"}
    if unknown_sex:
        raise ValueError("Unexpected values in 'Sex': " + ", ".join(sorted(unknown_sex)))

    return df.reset_index(drop=True)


def build_preprocessor() -> ColumnTransformer:
    """Preprocessing shared by both models (fitted inside each CV fold)."""

    numeric_pipeline = Pipeline(
        [
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )
    categorical_pipeline = Pipeline(
        [
            ("imputer", SimpleImputer(strategy="most_frequent")),
            # Dense output keeps the fitted feature matrix small and easy to inspect.
            ("onehot", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
        ]
    )
    return ColumnTransformer(
        transformers=[
            ("num", numeric_pipeline, NUMERICAL_FEATURES),
            ("binary", "passthrough", BINARY_FEATURES),  # Sex is already 1/0
            ("cat", categorical_pipeline, CATEGORICAL_FEATURES),
        ],
        remainder="drop",
        verbose_feature_names_out=False,
    )


def build_pipeline(model_name: str) -> Pipeline:
    """Return a complete, unfitted pipeline for the requested model."""

    if model_name == "Random Forest":
        estimator = RandomForestClassifier(random_state=RANDOM_STATE)
    elif model_name == "Logistic Regression":
        estimator = LogisticRegression(max_iter=1000)
    else:
        raise ValueError(f"Unknown model: {model_name}")

    return Pipeline([("prep", build_preprocessor()), ("model", estimator)])


def parameter_grid(model_name: str) -> dict[str, list[Any]]:
    """Hyperparameter grids kept aligned with the original assignment."""

    if model_name == "Random Forest":
        return {
            "model__n_estimators": [100, 300],
            "model__max_depth": [5, 7, 10],
            "model__class_weight": [None, "balanced"],
        }
    if model_name == "Logistic Regression":
        return {
            "model__C": [0.01, 0.1, 1, 10],
            "model__class_weight": [None, "balanced"],
        }
    raise ValueError(f"Unknown model: {model_name}")


# ---------------------------------------------------------------------------
# Training and evaluation
# ---------------------------------------------------------------------------
def _cv_summary(search: GridSearchCV) -> dict[str, float]:
    """Collect CV mean/std for every tracked metric at the selected settings."""

    results = search.cv_results_
    index = int(search.best_index_)
    return {
        "f1_mean": float(results["mean_test_f1"][index]),
        "f1_std": float(results["std_test_f1"][index]),
        "roc_auc_mean": float(results["mean_test_roc_auc"][index]),
        "roc_auc_std": float(results["std_test_roc_auc"][index]),
        "accuracy_mean": float(results["mean_test_accuracy"][index]),
        "accuracy_std": float(results["std_test_accuracy"][index]),
    }


def _clean_params(params: dict[str, Any]) -> dict[str, Any]:
    """Strip the pipeline prefix so parameters read naturally in the UI."""

    cleaned: dict[str, Any] = {}
    for key, value in params.items():
        name = key.split("__", 1)[-1]
        if isinstance(value, (np.integer,)):
            value = int(value)
        elif isinstance(value, (np.floating,)):
            value = float(value)
        cleaned[name] = value
    return cleaned


def _positive_probability(pipeline: Pipeline, features: pd.DataFrame) -> np.ndarray:
    classifier = pipeline.named_steps["model"]
    positive_index = [int(value) for value in classifier.classes_].index(1)
    return np.asarray(pipeline.predict_proba(features), dtype=float)[:, positive_index]


def evaluate_on_test(
    pipeline: Pipeline,
    features_test: pd.DataFrame,
    y_test: pd.Series,
) -> dict[str, Any]:
    """Compute threshold-based metrics, ROC data and confusion matrix."""

    predictions = pipeline.predict(features_test)
    probabilities = _positive_probability(pipeline, features_test)

    false_positive_rate, true_positive_rate, _ = roc_curve(y_test, probabilities)
    matrix = confusion_matrix(y_test, predictions, labels=[0, 1])

    return {
        "test": {
            "accuracy": float(accuracy_score(y_test, predictions)),
            "precision": float(precision_score(y_test, predictions, zero_division=0)),
            "recall": float(recall_score(y_test, predictions, zero_division=0)),
            "f1": float(f1_score(y_test, predictions, zero_division=0)),
            "roc_auc": float(roc_auc_score(y_test, probabilities)),
        },
        "confusion_matrix": {
            "tn": int(matrix[0, 0]),
            "fp": int(matrix[0, 1]),
            "fn": int(matrix[1, 0]),
            "tp": int(matrix[1, 1]),
        },
        "roc_curve": {
            "fpr": [round(float(value), 5) for value in false_positive_rate],
            "tpr": [round(float(value), 5) for value in true_positive_rate],
        },
    }


def _friendly_feature_name(raw_name: str) -> str:
    key = raw_name.split("__", 1)[-1]
    return TRANSFORMED_FEATURE_LABELS.get(key, key)


def extract_drivers(pipeline: Pipeline, model_name: str) -> list[dict[str, Any]]:
    """Global model-specific drivers: RF importances or LR coefficients."""

    preprocessor = pipeline.named_steps["prep"]
    classifier = pipeline.named_steps["model"]
    raw_names = [str(name).split("__", 1)[-1] for name in preprocessor.get_feature_names_out()]

    if model_name == "Random Forest":
        values = [float(value) for value in classifier.feature_importances_]
        drivers = [
            {
                "feature": raw,
                "label": _friendly_feature_name(raw),
                "importance": value,
            }
            for raw, value in zip(raw_names, values)
        ]
        return sorted(drivers, key=lambda item: item["importance"], reverse=True)

    values = [float(value) for value in classifier.coef_[0]]
    drivers = [
        {
            "feature": raw,
            "label": _friendly_feature_name(raw),
            "coefficient": value,
            "odds_ratio": float(np.exp(value)),
        }
        for raw, value in zip(raw_names, values)
    ]
    return sorted(drivers, key=lambda item: item["coefficient"], reverse=True)


def summarise_dataset(
    df: pd.DataFrame,
    train_rows: int,
    test_rows: int,
) -> dict[str, Any]:
    """Aggregate dataset facts so the app never needs the raw CSV at runtime."""

    total = int(len(df))
    survived = int(df[TARGET].sum())

    def group_summary(column: str, key_name: str) -> list[dict[str, Any]]:
        rows: list[dict[str, Any]] = []
        for group_value, group in df.groupby(column, dropna=True):
            if isinstance(group_value, (np.integer,)):
                group_value = int(group_value)
            elif isinstance(group_value, (np.floating,)):
                group_value = float(group_value)
            count = int(len(group))
            group_survived = int(group[TARGET].sum())
            rows.append(
                {
                    key_name: group_value,
                    "passengers": count,
                    "survived": group_survived,
                    "survival_rate": float(group_survived / count) if count else 0.0,
                }
            )
        return rows

    sex_summary = sorted(
        group_summary("Sex", "sex"),
        key=lambda item: ["female", "male"].index(item["sex"])
        if item["sex"] in ("female", "male")
        else 99,
    )
    class_summary = sorted(group_summary("Pclass", "pclass"), key=lambda item: item["pclass"])

    age = df["Age"].dropna()
    fare = df["Fare"].dropna()
    missing_values = {}
    for column in ("Age", "Cabin", "Embarked"):
        if column in df.columns:
            missing_values[column] = int(df[column].isna().sum())

    return {
        "rows": total,
        "survived": survived,
        "not_survived": total - survived,
        "survival_rate": float(survived / total),
        "train_rows": int(train_rows),
        "test_rows": int(test_rows),
        "columns": list(df.columns),
        "survival_by_sex": sex_summary,
        "survival_by_class": class_summary,
        "age_summary": {
            "mean": float(age.mean()),
            "median": float(age.median()),
            "min": float(age.min()),
            "max": float(age.max()),
        },
        "fare_summary": {
            "mean": float(fare.mean()),
            "median": float(fare.median()),
            "min": float(fare.min()),
            "max": float(fare.max()),
        },
        "missing_values": missing_values,
    }


def _to_native(value: Any) -> Any:
    """Recursively convert NumPy scalars/arrays into JSON-friendly values."""

    if isinstance(value, dict):
        return {str(key): _to_native(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_to_native(item) for item in value]
    if isinstance(value, np.ndarray):
        return [_to_native(item) for item in value.tolist()]
    if isinstance(value, np.generic):
        return value.item()
    if isinstance(value, Path):
        return str(value)
    return value


@contextmanager
def _quiet_known_solver_warning():
    """Silence the harmless scikit-learn 1.6 + SciPy 1.18 'iprint' warning.

    Grid search runs fits in joblib worker processes, so the filter is also
    passed through ``PYTHONWARNINGS`` while workers start. Only this specific
    message is ignored; all other warnings remain visible.
    """

    key = "PYTHONWARNINGS"
    previous = os.environ.get(key)
    filter_text = "ignore:Unknown solver options"
    os.environ[key] = f"{previous},{filter_text}" if previous else filter_text
    try:
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", message="Unknown solver options: iprint")
            yield
    finally:
        if previous is None:
            os.environ.pop(key, None)
        else:
            os.environ[key] = previous


# ---------------------------------------------------------------------------
# End-to-end training entry point
# ---------------------------------------------------------------------------
def train_and_save(
    data_path: str | Path = DATA_PATH,
    output_dir: str | Path = ARTIFACTS_DIR,
) -> dict[str, Any]:
    """Train both models, evaluate them and write the bundle plus reports.

    Returns the saved bundle dictionary.
    """

    data_path = Path(data_path)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    df = load_training_data(data_path)
    X_raw = df[RAW_FEATURES].copy()
    y = df[TARGET].astype(int)

    # Feature engineering is applied once; preprocessing is fitted per fold
    # inside the pipeline to prevent data leakage.
    X = build_feature_frame(X_raw)

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=TEST_SIZE,
        random_state=RANDOM_STATE,
    )

    cv = StratifiedKFold(n_splits=CV_FOLDS, shuffle=True, random_state=RANDOM_STATE)
    scoring = {"f1": "f1", "roc_auc": "roc_auc", "accuracy": "accuracy"}

    model_metrics: dict[str, dict[str, Any]] = {}
    searches: dict[str, GridSearchCV] = {}

    with _quiet_known_solver_warning():
        for model_name in MODEL_NAMES:
            search = GridSearchCV(
                estimator=build_pipeline(model_name),
                param_grid=parameter_grid(model_name),
                scoring=scoring,
                refit=SELECTION_METRIC,
                cv=cv,
                n_jobs=-1,
                error_score="raise",
            )
            search.fit(X_train, y_train)
            searches[model_name] = search

            # best_estimator_ is a complete pipeline refitted on all training rows.
            pipeline: Pipeline = search.best_estimator_
            evaluation = evaluate_on_test(pipeline, X_test, y_test)

            model_metrics[model_name] = {
                "test": evaluation["test"],
                "cv": _cv_summary(search),
                "confusion_matrix": evaluation["confusion_matrix"],
                "roc_curve": evaluation["roc_curve"],
                "best_params": _clean_params(search.best_params_),
                "drivers": extract_drivers(pipeline, model_name),
            }

    # Select on cross-validation F1 only; the test set is used for reporting,
    # never for choosing the recommended model.
    recommended_model = max(
        MODEL_NAMES,
        key=lambda name: model_metrics[name]["cv"]["f1_mean"],
    )

    training_metadata = {
        "random_state": RANDOM_STATE,
        "test_size": TEST_SIZE,
        "cv_folds": CV_FOLDS,
        "selection_metric": "cross-validation F1",
        "scoring": scoring,
        "library_versions": {
            "scikit-learn": sklearn.__version__,
            "pandas": pd.__version__,
            "numpy": np.__version__,
            "joblib": joblib.__version__,
        },
        "python_version": platform.python_version(),
        # Store only the file name so the bundle stays portable and does not
        # leak a local filesystem path when shared or deployed.
        "dataset_file": data_path.name,
    }

    created_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    bundle: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "created_at": created_at,
        "target": TARGET,
        "raw_features": RAW_FEATURES,
        "model_features": MODEL_FEATURES,
        "models": {name: searches[name].best_estimator_ for name in MODEL_NAMES},
        "recommended_model": recommended_model,
        "metrics": model_metrics,
        "dataset": summarise_dataset(df, len(X_train), len(X_test)),
        "training": training_metadata,
    }

    bundle_path = output_dir / BUNDLE_PATH.name
    metrics_path = output_dir / METRICS_PATH.name
    comparison_path = output_dir / COMPARISON_CSV_PATH.name

    joblib.dump(bundle, bundle_path, compress=3)

    # Human-readable exports for reports; the app reads the bundle above.
    report = {
        "schema_version": SCHEMA_VERSION,
        "created_at": created_at,
        "recommended_model": recommended_model,
        "selection_metric": training_metadata["selection_metric"],
        "dataset": bundle["dataset"],
        "training": training_metadata,
        "models": model_metrics,
    }
    metrics_path.write_text(json.dumps(_to_native(report), indent=2, ensure_ascii=False), encoding="utf-8")

    rows = []
    for model_name in MODEL_NAMES:
        test = model_metrics[model_name]["test"]
        cv_scores = model_metrics[model_name]["cv"]
        rows.append(
            {
                "Model": model_name,
                "Accuracy": round(test["accuracy"] * 100, 2),
                "Precision": round(test["precision"] * 100, 2),
                "Recall": round(test["recall"] * 100, 2),
                "F1-Score": round(test["f1"] * 100, 2),
                "ROC-AUC": round(test["roc_auc"] * 100, 2),
                "CV F1": round(cv_scores["f1_mean"] * 100, 2),
                "CV F1 Std": round(cv_scores["f1_std"] * 100, 2),
                "CV ROC-AUC": round(cv_scores["roc_auc_mean"] * 100, 2),
                "Recommended": model_name == recommended_model,
            }
        )
    comparison = pd.DataFrame(rows).set_index("Model")
    comparison.to_csv(comparison_path, encoding="utf-8")

    return bundle


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------
def _parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Train and evaluate the Titanic survival models."
    )
    parser.add_argument(
        "--data",
        type=Path,
        default=DATA_PATH,
        help=f"Path to the Kaggle training CSV (default: {DATA_PATH}).",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=ARTIFACTS_DIR,
        help=f"Folder for the bundle and reports (default: {ARTIFACTS_DIR}).",
    )
    return parser.parse_args(argv)


def _print_summary(bundle: dict[str, Any], output_dir: Path) -> None:
    dataset = bundle["dataset"]
    print("Titanic Survival Predictor - training complete")
    print("-" * 58)
    print(
        f"Dataset: {dataset['rows']} passengers | {dataset['survived']} survived "
        f"({dataset['survival_rate'] * 100:.1f}%)"
    )
    print(f"Split: {dataset['train_rows']} train / {dataset['test_rows']} test")
    print(f"Cross-validation: {bundle['training']['cv_folds']}-fold StratifiedKFold")
    print()
    header = f"{'Model':<22}{'Acc':>7}{'Prec':>7}{'Rec':>7}{'F1':>7}{'AUC':>7}{'CV F1':>9}"
    print(header)
    print("-" * len(header))
    for name in MODEL_NAMES:
        test = bundle["metrics"][name]["test"]
        cv_scores = bundle["metrics"][name]["cv"]
        print(
            f"{name:<22}{test['accuracy'] * 100:>6.1f}%{test['precision'] * 100:>6.1f}%"
            f"{test['recall'] * 100:>6.1f}%{test['f1'] * 100:>6.1f}%"
            f"{test['roc_auc'] * 100:>6.1f}%{cv_scores['f1_mean'] * 100:>7.1f}%"
        )
    print()
    print(f"Recommended model (by CV F1): {bundle['recommended_model']}")
    for name in MODEL_NAMES:
        params = bundle["metrics"][name]["best_params"]
        readable = ", ".join(f"{key}={value}" for key, value in params.items())
        print(f"  {name} settings: {readable}")
    print()
    print(f"Bundle:     {output_dir / BUNDLE_PATH.name}")
    print(f"Metrics:    {output_dir / METRICS_PATH.name}")
    print(f"Comparison: {output_dir / COMPARISON_CSV_PATH.name}")
    print()
    print("Next step: streamlit run app.py")


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(argv)
    try:
        bundle = train_and_save(data_path=args.data, output_dir=args.output_dir)
    except (FileNotFoundError, ValueError) as exc:
        print(f"Training failed: {exc}", file=sys.stderr)
        return 1
    _print_summary(bundle, args.output_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
