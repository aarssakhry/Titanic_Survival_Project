"""Input validation for single-passenger and uploaded-CSV predictions."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import numpy as np
import pandas as pd

from .config import BATCH_MAX_ROWS, EMBARKED_PORTS, INPUT_LIMITS, RAW_FEATURES


@dataclass(frozen=True)
class ValidationIssue:
    """A single problem found while validating passenger data."""

    row: int | None
    column: str
    message: str


@dataclass
class BatchValidationResult:
    """Outcome of validating an uploaded passenger manifest."""

    total_rows: int
    frame: pd.DataFrame | None = None
    issues: list[ValidationIssue] = field(default_factory=list)

    @property
    def is_valid(self) -> bool:
        return not self.issues and self.frame is not None

    def issues_frame(self, limit: int | None = None) -> pd.DataFrame:
        """Return issues as a tidy frame for display (CSV line numbers)."""

        rows = self.issues if limit is None else self.issues[:limit]
        return pd.DataFrame(
            [
                {
                    "CSV row": issue.row if issue.row is not None else "File",
                    "Column": issue.column,
                    "Problem": issue.message,
                }
                for issue in rows
            ]
        )


def _is_blank(value: Any) -> bool:
    if value is None:
        return True
    if isinstance(value, str) and not value.strip():
        return True
    try:
        return bool(pd.isna(value))
    except (TypeError, ValueError):
        return False


def _as_number(value: Any) -> float | None:
    try:
        number = pd.to_numeric(value)
    except (TypeError, ValueError):
        return None
    if pd.isna(number):
        return None
    try:
        return float(number)
    except (TypeError, ValueError):
        return None


def _is_integer(value: float) -> bool:
    return float(value).is_integer()


def validate_passenger_frame(
    df: pd.DataFrame,
    *,
    max_rows: int = BATCH_MAX_ROWS,
) -> BatchValidationResult:
    """Validate raw passenger fields and return normalised values.

    File-level problems (for example missing columns) return no frame.
    Row-level problems are collected with 1-based CSV line numbers (the header
    is line 1) so users can find them in a spreadsheet.
    """

    if not isinstance(df, pd.DataFrame):
        return BatchValidationResult(
            total_rows=0,
            issues=[ValidationIssue(None, "File", "The upload could not be read as a table.")],
        )

    frame = df.copy()
    frame.columns = [str(column).strip() for column in frame.columns]

    total_rows = int(len(frame))
    if total_rows == 0:
        return BatchValidationResult(
            total_rows=0,
            issues=[ValidationIssue(None, "File", "The file has a header but no passenger rows.")],
        )

    if total_rows > max_rows:
        return BatchValidationResult(
            total_rows=total_rows,
            issues=[
                ValidationIssue(
                    None,
                    "File",
                    f"The file has {total_rows:,} rows; the limit is {max_rows:,} passengers per upload.",
                )
            ],
        )

    duplicated = sorted({column for column in frame.columns if list(frame.columns).count(column) > 1})
    if duplicated:
        return BatchValidationResult(
            total_rows=total_rows,
            issues=[
                ValidationIssue(
                    None,
                    "File",
                    "Duplicate column name(s): " + ", ".join(duplicated) + ". Rename them and try again.",
                )
            ],
        )

    missing = [column for column in RAW_FEATURES if column not in frame.columns]
    if missing:
        return BatchValidationResult(
            total_rows=total_rows,
            issues=[
                ValidationIssue(
                    None,
                    "File",
                    "Missing required column(s): " + ", ".join(missing) + ".",
                )
            ],
        )

    # Object/float columns mirror the dtypes present in the Kaggle training CSV,
    # so the fitted imputers and encoders see familiar inputs.
    clean = pd.DataFrame(
        {
            "Pclass": pd.Series([None] * total_rows, dtype="object"),
            "Sex": pd.Series([None] * total_rows, dtype="object"),
            "Age": np.full(total_rows, np.nan, dtype=float),
            "Fare": np.full(total_rows, np.nan, dtype=float),
            "SibSp": pd.Series([None] * total_rows, dtype="object"),
            "Parch": pd.Series([None] * total_rows, dtype="object"),
            "Embarked": pd.Series([np.nan] * total_rows, dtype="object"),
        }
    )

    issues: list[ValidationIssue] = []
    age_min, age_max = INPUT_LIMITS["Age"]["min"], INPUT_LIMITS["Age"]["max"]
    fare_min, fare_max = INPUT_LIMITS["Fare"]["min"], INPUT_LIMITS["Fare"]["max"]
    sibsp_min, sibsp_max = INPUT_LIMITS["SibSp"]["min"], INPUT_LIMITS["SibSp"]["max"]
    parch_min, parch_max = INPUT_LIMITS["Parch"]["min"], INPUT_LIMITS["Parch"]["max"]

    for position, (_, row) in enumerate(frame.iterrows()):
        csv_row = position + 2  # header occupies CSV line 1
        row_has_issue = False

        # --- Passenger class -------------------------------------------------
        raw_pclass = row["Pclass"]
        if _is_blank(raw_pclass):
            issues.append(ValidationIssue(csv_row, "Pclass", "is required (1, 2 or 3)."))
            row_has_issue = True
        else:
            pclass = _as_number(raw_pclass)
            if pclass is None or not _is_integer(pclass) or pclass not in (1, 2, 3):
                issues.append(ValidationIssue(csv_row, "Pclass", "must be 1, 2 or 3."))
                row_has_issue = True
            else:
                clean.at[position, "Pclass"] = int(pclass)

        # --- Sex -------------------------------------------------------------
        raw_sex = row["Sex"]
        if _is_blank(raw_sex):
            issues.append(ValidationIssue(csv_row, "Sex", "is required (male or female)."))
            row_has_issue = True
        else:
            sex = str(raw_sex).strip().lower()
            if sex not in ("male", "female"):
                issues.append(ValidationIssue(csv_row, "Sex", "must be 'male' or 'female'."))
                row_has_issue = True
            else:
                clean.at[position, "Sex"] = sex

        # --- Age (optional; blank values are imputed by the pipeline) --------
        raw_age = row["Age"]
        if not _is_blank(raw_age):
            age = _as_number(raw_age)
            if age is None:
                issues.append(ValidationIssue(csv_row, "Age", "must be a number or left blank."))
                row_has_issue = True
            elif age < age_min or age > age_max:
                issues.append(
                    ValidationIssue(csv_row, "Age", f"must be between {age_min:g} and {age_max:g} years.")
                )
                row_has_issue = True
            else:
                clean.at[position, "Age"] = age

        # --- Fare (optional; blank values are imputed by the pipeline) -------
        raw_fare = row["Fare"]
        if not _is_blank(raw_fare):
            fare = _as_number(raw_fare)
            if fare is None:
                issues.append(ValidationIssue(csv_row, "Fare", "must be a number or left blank."))
                row_has_issue = True
            elif fare < fare_min or fare > fare_max:
                issues.append(
                    ValidationIssue(csv_row, "Fare", f"must be between {fare_min:g} and {fare_max:g}.")
                )
                row_has_issue = True
            else:
                clean.at[position, "Fare"] = fare

        # --- SibSp / Parch ---------------------------------------------------
        for column, low, high in (
            ("SibSp", sibsp_min, sibsp_max),
            ("Parch", parch_min, parch_max),
        ):
            raw_value = row[column]
            if _is_blank(raw_value):
                issues.append(
                    ValidationIssue(csv_row, column, f"is required (whole number from {low} to {high}).")
                )
                row_has_issue = True
                continue
            number = _as_number(raw_value)
            if number is None or not _is_integer(number) or number < low or number > high:
                issues.append(
                    ValidationIssue(csv_row, column, f"must be a whole number from {low} to {high}.")
                )
                row_has_issue = True
            else:
                clean.at[position, column] = int(number)

        # --- Embarked (optional; blank values are imputed by the pipeline) ---
        raw_embarked = row["Embarked"]
        if not _is_blank(raw_embarked):
            embarked = str(raw_embarked).strip().upper()
            if embarked not in EMBARKED_PORTS:
                issues.append(
                    ValidationIssue(csv_row, "Embarked", "must be S, C, Q, or left blank.")
                )
                row_has_issue = True
            else:
                clean.at[position, "Embarked"] = embarked

    if issues:
        # No partial predictions: an invalid file must be fixed before use.
        return BatchValidationResult(total_rows=total_rows, frame=None, issues=issues)

    clean = clean.astype(
        {
            "Pclass": "int64",
            "Sex": "object",
            "Age": "float64",
            "Fare": "float64",
            "SibSp": "int64",
            "Parch": "int64",
            "Embarked": "object",
        }
    )
    return BatchValidationResult(total_rows=total_rows, frame=clean, issues=[])
