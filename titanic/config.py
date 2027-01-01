"""Project-wide constants and paths.

This module is the single source of truth for feature names, limits, model
names, and file locations. Both the training script and the Streamlit app
import from here so their contracts cannot drift apart.
"""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
DATA_PATH = ROOT / "data" / "train.csv"
ARTIFACTS_DIR = ROOT / "artifacts"
BUNDLE_PATH = ARTIFACTS_DIR / "titanic_bundle.joblib"
METRICS_PATH = ARTIFACTS_DIR / "metrics.json"
COMPARISON_CSV_PATH = ARTIFACTS_DIR / "model_comparison.csv"
ASSETS_DIR = ROOT / "assets"

# ---------------------------------------------------------------------------
# Artifact contract
# ---------------------------------------------------------------------------
SCHEMA_VERSION = 1
APP_NAME = "Titanic Survival Predictor"
TARGET = "Survived"

# Friendly fields collected from a passenger / uploaded CSV.
RAW_FEATURES = ["Pclass", "Sex", "Age", "Fare", "SibSp", "Parch", "Embarked"]

# Ordered columns handed to the fitted preprocessing pipeline.
MODEL_FEATURES = ["Pclass", "Sex", "Age", "Fare", "FamilySize", "Embarked"]
NUMERICAL_FEATURES = ["Pclass", "Age", "Fare", "FamilySize"]
BINARY_FEATURES = ["Sex"]
CATEGORICAL_FEATURES = ["Embarked"]

MODEL_NAMES = ("Logistic Regression", "Random Forest")
MODEL_SLUGS = {"Logistic Regression": "lr", "Random Forest": "rf"}
MODEL_COLORS = {"Logistic Regression": "#1F5D99", "Random Forest": "#3BA7B8"}
MODEL_SHORT_NAMES = {"Logistic Regression": "Logistic Regression", "Random Forest": "Random Forest"}

SEX_ENCODING = {"female": 0, "male": 1}
EMBARKED_PORTS = {"S": "Southampton", "C": "Cherbourg", "Q": "Queenstown"}

# Historical-plausible input limits enforced by the UI and CSV validator.
# (Training data ranges are narrower: Age 0.42-80, Fare 0-512.33, SibSp 0-8,
# Parch 0-6.)
INPUT_LIMITS = {
    "Age": {"min": 0.0, "max": 100.0},
    "Fare": {"min": 0.0, "max": 1000.0},
    "SibSp": {"min": 0, "max": 10},
    "Parch": {"min": 0, "max": 10},
}

BATCH_MAX_ROWS = 5000
BATCH_MAX_FILE_MB = 5

# ---------------------------------------------------------------------------
# Training configuration
# ---------------------------------------------------------------------------
RANDOM_STATE = 42
TEST_SIZE = 0.2
CV_FOLDS = 5
SELECTION_METRIC = "f1"

# Short, human-friendly labels for model inputs.
FEATURE_INFO = {
    "Pclass": {
        "title": "Passenger class",
        "short": "Class",
        "description": "A proxy for socioeconomic status: 1st, 2nd or 3rd class.",
    },
    "Sex": {
        "title": "Sex",
        "short": "Sex",
        "description": "Recorded as female or male on the passenger list.",
    },
    "Age": {
        "title": "Age",
        "short": "Age",
        "description": "Age in years. Missing training values were imputed with the median.",
    },
    "Fare": {
        "title": "Ticket fare",
        "short": "Fare",
        "description": "Passenger fare in pounds sterling (1912). Missing values were imputed.",
    },
    "FamilySize": {
        "title": "Family size",
        "short": "Family size",
        "description": "Siblings/spouses + parents/children + the passenger (SibSp + Parch + 1).",
    },
    "Embarked": {
        "title": "Port of embarkation",
        "short": "Embarked",
        "description": "Southampton (S), Cherbourg (C) or Queenstown (Q).",
    },
}

# Clean labels for the one-hot encoded / preprocessed model columns.
TRANSFORMED_FEATURE_LABELS = {
    "Pclass": "Passenger class",
    "Age": "Age",
    "Fare": "Fare",
    "FamilySize": "Family size",
    "Sex": "Sex (male)",
    "Embarked_C": "Embarked - Cherbourg",
    "Embarked_Q": "Embarked - Queenstown",
    "Embarked_S": "Embarked - Southampton",
}
