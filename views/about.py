"""About the dataset, features, method and limitations."""

from __future__ import annotations

import streamlit as st

from titanic.charts import dataset_survival_chart
from titanic.components import (
    callout,
    feature_cards,
    page_header,
    render_html,
    section_head,
    stat_grid,
)
from titanic.runtime import get_bundle


def _features_html(dataset: dict) -> str:
    missing = dataset.get("missing_values", {})
    age_missing = int(missing.get("Age", 0))
    embarked_missing = int(missing.get("Embarked", 0))

    features = [
        (
            "Pclass",
            "Passenger class",
            "1st, 2nd or 3rd class — a proxy for wealth and social status aboard the ship.",
        ),
        ("Sex", "Sex", "Recorded as female or male on the passenger list."),
        (
            "Age",
            "Age in years",
            f"{age_missing} training values are missing; the pipeline fills them with the median age inside each fold.",
        ),
        (
            "Fare",
            "Ticket fare",
            "Passenger fare in 1912 pounds sterling. Missing values would be median-imputed.",
        ),
        (
            "FamilySize",
            "Travelling party size",
            "Derived as SibSp + Parch + 1 — siblings/spouses plus parents/children plus the passenger.",
        ),
        (
            "Embarked",
            "Port of embarkation",
            f"Southampton (S), Cherbourg (C) or Queenstown (Q). {embarked_missing} training values are missing and mode-imputed.",
        ),
    ]
    cards = "".join(
        '<div class="about-feature">'
        '<div class="about-feature-top">'
        f'<span class="code">{code}</span><h4>{title}</h4>'
        "</div>"
        f"<p>{description}</p>"
        "</div>"
        for code, title, description in features
    )
    return (
        '<div class="panel-head">'
        '<div class="eyebrow">The six inputs</div>'
        "<h3>What each model sees</h3>"
        "<p>Both pipelines use exactly these engineered features. No names, ticket numbers, cabins or "
        "other identifiers are used.</p>"
        "</div>"
        f'<div class="about-feature-grid">{cards}</div>'
    )


def render() -> None:
    bundle = get_bundle()
    dataset = bundle["dataset"]
    training = bundle["training"]
    sex_rows = dataset["survival_by_sex"]
    class_rows = dataset["survival_by_class"]

    render_html(
        page_header(
            "About the project",
            "The story behind the prediction",
            "How the historical data was prepared, what the two models learn from it, and why every "
            "number on this site should be read with context.",
        )
    )

    age = dataset["age_summary"]
    fare = dataset["fare_summary"]
    render_html(
        stat_grid(
            [
                {
                    "label": "Passengers in the data",
                    "value": f"{dataset['rows']:,}",
                    "helper": "Labelled records from the Kaggle Titanic training set.",
                    "icon": "users",
                },
                {
                    "label": "Survived",
                    "value": f"{dataset['survived']:,}",
                    "helper": f"{dataset['survival_rate'] * 100:.1f}% of passengers in the dataset.",
                    "icon": "activity",
                    "tone": "aqua",
                },
                {
                    "label": "Average age",
                    "value": f"{age['mean']:.1f} yrs",
                    "helper": f"Median {age['median']:.1f} · range {age['min']:.1f} to {age['max']:.0f} years.",
                    "icon": "compass",
                },
                {
                    "label": "Median fare",
                    "value": f"£{fare['median']:,.2f}",
                    "helper": f"Mean £{fare['mean']:,.2f} · 1912 pounds sterling.",
                    "icon": "ship",
                    "tone": "brass",
                },
            ],
            columns=4,
        )
    )

    # ------------------------------------------------------------------
    # Historical survival patterns
    # ------------------------------------------------------------------
    render_html(
        section_head(
            "Survival in the historical record",
            "Who survived? The data shows clear patterns",
            "Before any model is trained, the raw counts already tell a striking story. These are "
            "descriptive rates for all 891 labelled passengers — not model predictions.",
        )
    )

    sex_col, class_col = st.columns(2, gap="medium")
    with sex_col:
        with st.container(key="chart_data_sex"):
            render_html(
                '<div class="chart-title">Survival rate by sex</div>'
                '<p class="chart-sub">Share of passengers who survived, with group sizes in the tooltip.</p>'
            )
            st.altair_chart(
                dataset_survival_chart(
                    sex_rows,
                    key="sex",
                    order=["Female", "Male"],
                    colors=["#1F6FB2", "#7BC9DD"],
                    label_map={"female": "Female", "male": "Male"},
                ),
                width="stretch",
                theme=None,
            )
    with class_col:
        with st.container(key="chart_data_class"):
            render_html(
                '<div class="chart-title">Survival rate by passenger class</div>'
                '<p class="chart-sub">First, second and third class, with group sizes in the tooltip.</p>'
            )
            st.altair_chart(
                dataset_survival_chart(
                    class_rows,
                    key="pclass",
                    order=["First class", "Second class", "Third class"],
                    colors=["#0F4C81", "#2F86BE", "#7BC9DD"],
                    label_map={1: "First class", 2: "Second class", 3: "Third class"},
                ),
                width="stretch",
                theme=None,
            )

    sex_by_key = {str(row["sex"]): row for row in sex_rows}
    class_by_key = {int(row["pclass"]): row for row in class_rows}
    female_rate = float(sex_by_key.get("female", {}).get("survival_rate", 0.0)) * 100
    male_rate = float(sex_by_key.get("male", {}).get("survival_rate", 0.0)) * 100
    first_rate = float(class_by_key.get(1, {}).get("survival_rate", 0.0)) * 100
    third_rate = float(class_by_key.get(3, {}).get("survival_rate", 0.0)) * 100
    render_html(
        callout(
            "Why sex and class dominate the models",
            f"<b>{female_rate:.1f}%</b> of women survived compared with <b>{male_rate:.1f}%</b> of men, and "
            f"<b>{first_rate:.1f}%</b> of first-class passengers survived compared with <b>{third_rate:.1f}%</b> "
            "in third class. Because the models learn from this record, those two features carry the "
            "largest influence on their predictions.",
            icon_name="chart",
        )
    )

    # ------------------------------------------------------------------
    # Method
    # ------------------------------------------------------------------
    render_html(
        section_head(
            "Method",
            "From raw passenger list to saved model bundle",
            "The same pipeline runs every time the training script is executed, with a fixed random seed "
            f"({training['random_state']}) so results are repeatable.",
        )
    )
    render_html(
        feature_cards(
            [
                {
                    "icon": "route",
                    "kicker": "Step 01",
                    "title": "Engineer shared features",
                    "body": "Sex becomes 1 for male and 0 for female, and FamilySize is derived as "
                    "SibSp + Parch + 1. Training and the app both call the same feature builder, so the "
                    "inputs can never drift apart.",
                },
                {
                    "icon": "layers",
                    "kicker": "Step 02",
                    "tone": "aqua",
                    "title": "Fit inside every fold",
                    "body": "Median imputation plus StandardScaler for numeric fields, a passthrough for "
                    "Sex, and mode imputation plus one-hot encoding for Embarked. Preprocessing is fitted "
                    "inside each cross-validation fold to prevent leakage.",
                },
                {
                    "icon": "shield",
                    "kicker": "Step 03",
                    "tone": "brass",
                    "title": "Select, then report honestly",
                    "body": "Grid search tunes both models with 5-fold stratified cross-validation on the "
                    "training split. The higher CV F1 becomes the recommended model; the 20% test set is "
                    "only used once for the final scorecard.",
                },
            ],
            columns=3,
        )
    )

    with st.container(key="about_features"):
        render_html(_features_html(dataset))

    # ------------------------------------------------------------------
    # Limitations & privacy
    # ------------------------------------------------------------------
    render_html(
        section_head(
            "Limits & responsible use",
            "What this project is — and is not",
            "A machine-learning exercise on a small historical dataset is a useful learning tool, but it "
            "should never be treated as a real survival oracle.",
        )
    )
    render_html(
        feature_cards(
            [
                {
                    "icon": "database",
                    "tone": "soft",
                    "title": "Small, historical sample",
                    "body": "Only 891 labelled passengers are available: 712 for training and 179 for "
                    "testing. One or two passengers can move a test score by more than a percentage point, "
                    "and the data describes 1912, not today.",
                },
                {
                    "icon": "scale",
                    "tone": "soft",
                    "title": "Correlation is not cause",
                    "body": "Sex, class and fare are entangled with many unrecorded circumstances of the "
                    "evacuation. A feature's weight in a model does not mean that changing it would cause "
                    "survival or death.",
                },
                {
                    "icon": "activity",
                    "tone": "soft",
                    "title": "Probabilities need context",
                    "body": "Logistic Regression and Random Forest outputs are not formally calibrated, and "
                    "neither saw cabin, ticket, name or lifeboat information. A 0.50 threshold makes the "
                    "verdict easy to read, not certain.",
                },
            ],
            columns=3,
        )
    )
    render_html(
        callout(
            "A note on privacy and respect",
            "The Titanic disaster was a real tragedy. This project explores historical records for "
            "education. Single-passenger inputs and uploaded CSVs are processed in memory for the current "
            "session only &mdash; the app has no database, analytics tracker or login, and it does not "
            "store your inputs. Batch files disappear when the session ends.",
            icon_name="lock",
            tone="brass",
        )
    )
    render_html(
        callout(
            "Dataset credit & reproducibility",
            "Data: the Kaggle <i>Titanic &mdash; Machine Learning from Disaster</i> training file "
            "(<b>train.csv</b>, 891 labelled passengers). Models are trained by running "
            "<b>python titanic_group_project.py</b>; the app loads only the resulting bundle and never "
            "retrains on its own.",
            icon_name="book",
        )
    )
