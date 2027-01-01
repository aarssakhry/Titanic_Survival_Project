"""Batch CSV prediction page."""

from __future__ import annotations

import csv
import io
from typing import Any

import pandas as pd
import streamlit as st

from titanic.components import callout, page_header, render_html, stat_grid
from titanic.config import BATCH_MAX_FILE_MB, BATCH_MAX_ROWS, RAW_FEATURES
from titanic.inference import predict_batch
from titanic.runtime import get_bundle
from titanic.validation import ValidationIssue, validate_passenger_frame

TEMPLATE_ROWS = [
    {"Pclass": 1, "Sex": "female", "Age": 29, "Fare": 80.0, "SibSp": 1, "Parch": 0, "Embarked": "S"},
    {"Pclass": 3, "Sex": "male", "Age": 25, "Fare": 7.8, "SibSp": 0, "Parch": 0, "Embarked": "S"},
    {"Pclass": 2, "Sex": "male", "Age": 6, "Fare": 26.0, "SibSp": 1, "Parch": 2, "Embarked": "C"},
]


def template_csv_bytes() -> bytes:
    """Three-row CSV template with the exact expected headers."""

    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=RAW_FEATURES, lineterminator="\n")
    writer.writeheader()
    writer.writerows(TEMPLATE_ROWS)
    return buffer.getvalue().encode("utf-8")


@st.cache_data(show_spinner=False)
def _read_uploaded_csv(payload: bytes) -> pd.DataFrame:
    """Read an uploaded CSV from memory, trying common encodings."""

    last_unicode_error: UnicodeDecodeError | None = None
    for encoding in ("utf-8-sig", "cp1252"):
        try:
            return pd.read_csv(io.BytesIO(payload), encoding=encoding)
        except UnicodeDecodeError as exc:
            last_unicode_error = exc
            continue
        except pd.errors.EmptyDataError as exc:
            raise ValueError("The uploaded file is empty. Add a header row and at least one passenger.") from exc
        except pd.errors.ParserError as exc:
            raise ValueError(
                "The CSV structure could not be parsed. Check for broken quotes or an unexpected delimiter."
            ) from exc
        except Exception as exc:  # pandas raises several parser-specific errors
            raise ValueError(
                "The file could not be read as a CSV. Check that it is comma-separated and has a header row."
            ) from exc
    raise ValueError(
        "The file encoding could not be read. Save it as UTF-8 CSV and upload it again."
    ) from last_unicode_error


def _normalise_columns(frame: pd.DataFrame) -> pd.DataFrame:
    cleaned = frame.copy()
    cleaned.columns = [str(column).strip() for column in cleaned.columns]
    return cleaned


def _render_upload_card() -> Any:
    """Render the upload / template card and return the uploaded file object."""

    with st.container(key="batch_upload_card"):
        render_html(
            """
            <div class="batch-steps">
              <div class="batch-step">
                <div class="batch-step-num">01</div>
                <div><b>Prepare the manifest</b><span>One passenger per row with the seven required columns.</span></div>
              </div>
              <div class="batch-step">
                <div class="batch-step-num">02</div>
                <div><b>Upload and validate</b><span>Each field is checked before any prediction runs.</span></div>
              </div>
              <div class="batch-step">
                <div class="batch-step-num">03</div>
                <div><b>Download results</b><span>Both models' probabilities and verdicts are appended to your rows.</span></div>
              </div>
            </div>
            """
        )

        upload_col, template_col = st.columns([1.5, 0.82], gap="large", vertical_alignment="center")
        with upload_col:
            uploaded = st.file_uploader(
                "Upload a passenger manifest (CSV)",
                type=["csv"],
                key="batch_uploader",
                max_upload_size=BATCH_MAX_FILE_MB,
                help=(
                    f"CSV only, up to {BATCH_MAX_ROWS:,} passenger rows and {BATCH_MAX_FILE_MB} MB. "
                    "Extra columns such as PassengerId or Name are kept in the results."
                ),
            )
        with template_col:
            render_html(
                """
                <div class="panel-head">
                  <div class="eyebrow">No file yet?</div>
                  <h3>Start from the template</h3>
                  <p>Three sample passenger rows with the exact headers the app expects.</p>
                </div>
                """
            )
            st.download_button(
                "Download CSV template",
                data=template_csv_bytes(),
                file_name="titanic_batch_template.csv",
                mime="text/csv",
                icon=":material/download:",
                on_click="ignore",
                key="batch_template_download",
                width="stretch",
            )

        codes = "".join(f"<code>{column}</code>" for column in RAW_FEATURES)
        render_html(
            f"""
            <div class="required-cols">
              <span>Required columns</span>{codes}
            </div>
            <div class="required-cols" style="margin-top: 0.35rem;">
              <span>Optional blanks: <b>Age</b>, <b>Fare</b> and <b>Embarked</b> may be empty &mdash;
              the training pipeline's imputers fill them. Extra columns are preserved in the output.</span>
            </div>
            """
        )
    return uploaded


def _render_issue_report(issues: list[ValidationIssue], total_rows: int) -> None:
    affected_rows = sorted({issue.row for issue in issues if issue.row is not None})
    file_level = any(issue.row is None for issue in issues)

    if file_level:
        detail = (
            "The file could not be scored because of the problem below. Fix it and upload the file again."
        )
    else:
        detail = (
            f"<b>{len(issues):,} issue(s)</b> across <b>{len(affected_rows):,}</b> of "
            f"{total_rows:,} row(s) need attention. No predictions were generated until every row is valid."
        )

    render_html(
        callout(
            "This manifest needs a few fixes",
            detail,
            icon_name="alert",
            tone="brass",
        )
    )
    issues_frame = pd.DataFrame(
        [
            {
                "CSV row": issue.row if issue.row is not None else "File",
                "Column": issue.column,
                "Problem": issue.message,
            }
            for issue in issues[:14]
        ]
    )
    st.dataframe(issues_frame, hide_index=True, width="stretch", height="auto")
    if not file_level:
        st.caption(
            "CSV row numbers include the header row (header = row 1), matching what you see in a "
            "spreadsheet. Age, Fare and Embarked may be left blank."
        )
    if len(issues) > 14:
        st.caption(f"Showing the first 14 of {len(issues):,} issues. Fix these, then upload again.")


def _column_config() -> dict[str, Any]:
    return {
        "lr_survival_probability": st.column_config.NumberColumn(
            "LR survival %",
            format="percent",
            help="Logistic Regression estimate of survival probability (stored as 0-1 in the CSV).",
        ),
        "lr_prediction": st.column_config.TextColumn("LR verdict"),
        "rf_survival_probability": st.column_config.NumberColumn(
            "RF survival %",
            format="percent",
            help="Random Forest estimate of survival probability (stored as 0-1 in the CSV).",
        ),
        "rf_prediction": st.column_config.TextColumn("RF verdict"),
        "recommended_model": st.column_config.TextColumn("Recommended model"),
        "recommended_prediction": st.column_config.TextColumn("Final verdict"),
        "models_agree": st.column_config.CheckboxColumn("Models agree"),
    }


def _render_scored_results(
    bundle: dict[str, Any],
    raw_frame: pd.DataFrame,
    clean_frame: pd.DataFrame,
) -> None:
    predictions = predict_batch(bundle, clean_frame)
    prediction_columns = list(predictions.columns)

    # Guard against a manifest that already contains columns with our output
    # names: replace those columns rather than creating duplicate headers.
    collisions = [column for column in raw_frame.columns if column in prediction_columns]
    original_columns = [column for column in raw_frame.columns if column not in prediction_columns]
    original_frame = raw_frame.drop(columns=collisions, errors="ignore").reset_index(drop=True)

    results = pd.concat([original_frame, predictions.reset_index(drop=True)], axis=1)
    preview = results[prediction_columns + original_columns]

    total = len(results)
    lr_survived = int((predictions["lr_prediction"] == "Survived").sum())
    rf_survived = int((predictions["rf_prediction"] == "Survived").sum())
    agreement = float(predictions["models_agree"].mean() * 100.0) if total else 0.0

    csv_payload = results.to_csv(index=False).encode("utf-8-sig")

    with st.container(key="batch_results_card"):
        head_col, download_col = st.columns([1.55, 0.72], gap="medium", vertical_alignment="bottom")
        with head_col:
            render_html(
                f"""
                <div class="batch-result-head">
                  <div>
                    <div class="eyebrow">Scored manifest</div>
                    <h3>{total:,} passenger{'s' if total != 1 else ''} ready</h3>
                    <p>Every row passed validation. Extra columns from your file were kept, and both
                    models' probabilities and verdicts are appended as new columns.</p>
                  </div>
                </div>
                """
            )
        with download_col:
            st.download_button(
                "Download results (CSV)",
                data=csv_payload,
                file_name="titanic_predictions.csv",
                mime="text/csv",
                icon=":material/download:",
                type="primary",
                on_click="ignore",
                key="batch_results_download",
                width="stretch",
            )

        render_html(
            stat_grid(
                [
                    {
                        "label": "Passengers scored",
                        "value": f"{total:,}",
                        "helper": "Rows validated and scored in memory.",
                        "icon": "users",
                    },
                    {
                        "label": "LR predicts survival",
                        "value": f"{lr_survived:,}",
                        "helper": f"{lr_survived / total * 100:.1f}% of uploaded passengers.",
                        "icon": "scale",
                    },
                    {
                        "label": "RF predicts survival",
                        "value": f"{rf_survived:,}",
                        "helper": f"{rf_survived / total * 100:.1f}% of uploaded passengers.",
                        "icon": "layers",
                        "tone": "aqua",
                    },
                    {
                        "label": "Models agree",
                        "value": f"{agreement:.1f}%",
                        "helper": "Rows where both models reach the same verdict.",
                        "icon": "split",
                        "tone": "brass",
                    },
                ],
                columns=4,
                tight=True,
            )
        )

        st.dataframe(
            preview,
            hide_index=True,
            width="stretch",
            height=min(430, 88 + 35 * total),
            column_order=prediction_columns + original_columns,
            column_config=_column_config(),
            key="batch_results_table",
        )
        collision_note = (
            " Existing columns with prediction names were replaced."
            if collisions
            else ""
        )
        st.caption(
            "Preview leads with the prediction columns; the downloaded CSV keeps your original column "
            "order and appends the seven prediction columns. Probabilities appear as percentages in the "
            "preview and are stored as 0–1 decimals in the CSV. The final verdict uses "
            f"{bundle['recommended_model']}, chosen by cross-validation F1.{collision_note}"
        )


def render() -> None:
    bundle = get_bundle()

    render_html(
        page_header(
            "Batch prediction",
            "Score a whole passenger manifest",
            "Upload a CSV of travellers and get survival probabilities from both models for every row. "
            "The file is validated first, then scored in memory — nothing is stored after your session ends.",
        )
    )

    uploaded = _render_upload_card()

    if uploaded is None:
        render_html(
            callout(
                "A note on missing values",
                "Age, Fare and Embarked may be left blank in a row. In training, Age and Fare were "
                "median-imputed and Embarked used the most frequent port, so the pipeline handles those "
                "gaps automatically. Pclass, Sex, SibSp and Parch are always required.",
                icon_name="info",
            )
        )
        return

    payload = uploaded.getvalue()
    if len(payload) > BATCH_MAX_FILE_MB * 1024 * 1024:
        st.error(
            f"This file is larger than {BATCH_MAX_FILE_MB} MB. Split it into smaller manifests and upload again."
        )
        return

    try:
        parsed = _read_uploaded_csv(payload)
    except ValueError as exc:
        st.error(str(exc))
        return

    raw_frame = _normalise_columns(parsed)
    validation = validate_passenger_frame(raw_frame, max_rows=BATCH_MAX_ROWS)

    if not validation.is_valid or validation.frame is None:
        _render_issue_report(validation.issues, validation.total_rows)
        return

    _render_scored_results(bundle, raw_frame, validation.frame)
