"""Overview / landing page."""

from __future__ import annotations

import streamlit as st

from titanic.components import (
    feature_cards,
    hero_art_svg,
    icon,
    render_html,
    section_head,
    stat_grid,
)
from titanic.config import MODEL_NAMES
from titanic.navigation import switch_to
from titanic.runtime import get_bundle


def render() -> None:
    bundle = get_bundle()
    dataset = bundle["dataset"]
    recommended = bundle["recommended_model"]
    recommended_metrics = bundle["metrics"][recommended]
    cv = recommended_metrics["cv"]
    test = recommended_metrics["test"]

    # ------------------------------------------------------------------
    # Hero
    # ------------------------------------------------------------------
    with st.container(key="hero"):
        left, right = st.columns([1.08, 0.92], gap="large", vertical_alignment="center")
        with left:
            render_html(
                """
                <div class="hero-copy">
                  <div class="hero-badge">
                    <span class="hero-badge-dot"></span>
                    RMS Titanic &middot; 1912
                  </div>
                  <div class="hero-title" role="heading" aria-level="1">A voyage through <em>the data.</em></div>
                  <p class="hero-lead">
                    Explore what passenger class, age, fare and family meant for survival
                    aboard the Titanic &mdash; with Logistic Regression and Random Forest
                    side by side.
                  </p>
                </div>
                """
            )
            cta_primary, cta_secondary = st.columns([1.04, 1.16], gap="small")
            with cta_primary:
                if st.button(
                    "Start a prediction",
                    type="primary",
                    icon=":material/arrow_forward:",
                    icon_position="right",
                    key="hero_predict",
                    width="stretch",
                ):
                    switch_to("predict")
            with cta_secondary:
                if st.button(
                    "Explore model insights",
                    type="secondary",
                    icon=":material/monitoring:",
                    key="hero_insights",
                    width="stretch",
                ):
                    switch_to("insights")
            render_html(
                '<div class="hero-meta">'
                f"<span>{icon('shield', 14)} Transparent two-model comparison</span>"
                f"<span>{icon('database', 14)} {dataset['rows']:,} historical passenger records</span>"
                f"<span>{icon('compass', 14)} No data leaves this session</span>"
                "</div>"
            )
        with right:
            render_html(f'<div class="hero-art">{hero_art_svg()}</div>')

    # ------------------------------------------------------------------
    # Dataset + model snapshot
    # ------------------------------------------------------------------
    render_html(
        stat_grid(
            [
                {
                    "label": "Passengers aboard",
                    "value": f"{dataset['rows']:,}",
                    "helper": "Labelled historical records used to train and evaluate.",
                    "icon": "users",
                },
                {
                    "label": "Overall survival",
                    "value": f"{dataset['survival_rate'] * 100:.1f}%",
                    "helper": f"{dataset['survived']:,} survived and {dataset['not_survived']:,} did not.",
                    "icon": "activity",
                    "tone": "aqua",
                },
                {
                    "label": "Models compared",
                    "value": str(len(MODEL_NAMES)),
                    "helper": "Logistic Regression and Random Forest, tuned and scored.",
                    "icon": "layers",
                },
                {
                    "label": "Held-out test set",
                    "value": f"{dataset['test_rows']:,}",
                    "helper": "Passengers kept aside for a final, unseen evaluation.",
                    "icon": "target",
                    "tone": "brass",
                },
            ],
            columns=4,
        )
    )

    # ------------------------------------------------------------------
    # Two models, one clear view
    # ------------------------------------------------------------------
    render_html(
        section_head(
            "What you can explore",
            "Two models, one clear view",
            "Each algorithm learns from the same passenger features but reasons about them differently. "
            "Seeing both makes the prediction easier to question, compare and understand.",
        )
    )
    render_html(
        feature_cards(
            [
                {
                    "icon": "scale",
                    "kicker": "Model 01",
                    "title": "Logistic Regression",
                    "body": "A transparent linear baseline. It weighs each feature's contribution, then "
                    "turns the combined evidence into a survival probability.",
                },
                {
                    "icon": "layers",
                    "kicker": "Model 02",
                    "tone": "aqua",
                    "title": "Random Forest",
                    "body": "An ensemble of decision trees. Each tree votes on the passenger, and the forest "
                    "averages those votes into a probability.",
                },
                {
                    "icon": "split",
                    "kicker": "Side by side",
                    "tone": "brass",
                    "title": "Compare before you conclude",
                    "body": "Every prediction shows both estimates, whether the models agree, and which one "
                    "is recommended using cross-validation — not test-set hindsight.",
                },
            ],
            columns=3,
        )
    )

    # ------------------------------------------------------------------
    # How it works + model snapshot
    # ------------------------------------------------------------------
    steps_col, snapshot_col = st.columns([1.16, 0.84], gap="large")

    with steps_col:
        with st.container(key="home_steps_card"):
            render_html(
                """
                <div class="panel-head">
                  <div class="eyebrow">How it works</div>
                  <h3>From passenger list to probability</h3>
                  <p>Three short steps take you from a historical profile to a result you can read with context.</p>
                </div>
                <div class="steps">
                  <div class="step">
                    <div class="step-num">01</div>
                    <div>
                      <h4>Share a passenger profile</h4>
                      <p>Choose a class, sex, age, fare, family group and port of embarkation &mdash; or start
                      from a ready-made historical-style preset.</p>
                    </div>
                  </div>
                  <div class="step">
                    <div class="step-num">02</div>
                    <div>
                      <h4>Both models weigh in</h4>
                      <p>Logistic Regression and Random Forest each estimate the probability of survival
                      using pipelines fitted in exactly the same way as during training.</p>
                    </div>
                  </div>
                  <div class="step">
                    <div class="step-num">03</div>
                    <div>
                      <h4>Read the result with context</h4>
                      <p>See the recommended estimate, compare both models, and check whether they agree.
                      A mixed verdict is your cue that the profile sits near the decision boundary.</p>
                    </div>
                  </div>
                </div>
                """
            )

    with snapshot_col:
        with st.container(key="snapshot_card"):
            render_html(
                f"""
                <div class="snapshot-eyebrow">{icon('sparkles', 15)} Model snapshot</div>
                <div class="snapshot-model">{recommended}</div>
                <p class="snapshot-copy">
                  Recommended by the highest 5-fold cross-validation F1 score
                  ({cv['f1_mean'] * 100:.1f}% &plusmn; {cv['f1_std'] * 100:.1f} points). The held-out test
                  set stays untouched until the final evaluation.
                </p>
                <div class="snapshot-stats">
                  <div class="snapshot-stat"><span>CV F1</span><b>{cv['f1_mean'] * 100:.1f}%</b></div>
                  <div class="snapshot-stat"><span>Test ROC-AUC</span><b>{test['roc_auc'] * 100:.1f}%</b></div>
                  <div class="snapshot-stat"><span>Test F1</span><b>{test['f1'] * 100:.1f}%</b></div>
                </div>
                """
            )
            if st.button(
                "Explore model insights",
                icon=":material/monitoring:",
                key="snapshot_insights",
                width="stretch",
            ):
                switch_to("insights")
