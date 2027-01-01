"""Model performance, explainability and training details."""

from __future__ import annotations

from datetime import datetime
from html import escape
from typing import Any

import streamlit as st

from titanic.charts import (
    confusion_heatmap,
    lr_coefficients_chart,
    metric_comparison_chart,
    rf_importance_chart,
    roc_chart,
)
from titanic.components import badge, callout, data_table, icon, page_header, render_html, stat_grid
from titanic.config import MODEL_NAMES
from titanic.runtime import get_bundle

PARAM_LABELS = {
    "C": "Regularization strength (C)",
    "class_weight": "Class weight",
    "n_estimators": "Number of trees",
    "max_depth": "Maximum tree depth",
}

MODEL_DESCRIPTIONS = {
    "Logistic Regression": "A linear model that fits a regularized logistic boundary to the passenger features.",
    "Random Forest": "An ensemble of decision trees that averages many different splits of the same data.",
}


def _pct(value: float, digits: int = 1) -> str:
    return f"{value * 100:.{digits}f}%"


def _fmt_param_value(value: Any) -> str:
    if value is None:
        return "None"
    if value == "balanced":
        return "Balanced"
    return str(value)


def _performance_table(bundle: dict[str, Any]) -> str:
    recommended = bundle["recommended_model"]
    metrics = bundle["metrics"]

    headers = [
        "Model",
        "Test accuracy",
        "Test precision",
        "Test recall",
        "Test F1",
        "Test ROC-AUC",
        "CV F1",
        "CV ROC-AUC",
    ]
    rows: list[list[str]] = []
    for model_name in MODEL_NAMES:
        test = metrics[model_name]["test"]
        cv = metrics[model_name]["cv"]
        is_recommended = model_name == recommended
        model_cell = f"<b>{escape(model_name)}</b> " + (
            badge("Recommended", "gold", "sparkles") if is_recommended else badge("Comparison", "soft")
        )
        rows.append(
            [
                model_cell,
                f'<span class="num-strong">{_pct(test["accuracy"])}</span>',
                f'<span class="num-strong">{_pct(test["precision"])}</span>',
                f'<span class="num-strong">{_pct(test["recall"])}</span>',
                f'<span class="num-strong">{_pct(test["f1"])}</span>',
                f'<span class="num-strong">{_pct(test["roc_auc"])}</span>',
                f'<span class="num-strong">{_pct(cv["f1_mean"])}</span> '
                f'<span class="num-muted">&plusmn; {cv["f1_std"] * 100:.1f}</span>',
                f'{_pct(cv["roc_auc_mean"])}',
            ]
        )

    highlight_index = list(MODEL_NAMES).index(recommended)
    return data_table(headers, rows, highlight=[highlight_index])


def _param_cards_html(bundle: dict[str, Any]) -> str:
    recommended = bundle["recommended_model"]
    cards = []
    for model_name in MODEL_NAMES:
        params = bundle["metrics"][model_name]["best_params"]
        chips = "".join(
            f'<div class="param-chip"><span>{escape(PARAM_LABELS.get(key, key))}</span>'
            f"<b>{escape(_fmt_param_value(value))}</b></div>"
            for key, value in params.items()
        )
        model_badge = (
            badge("Recommended", "gold", "sparkles")
            if model_name == recommended
            else badge("Comparison", "soft")
        )
        icon_tone = "" if model_name == "Logistic Regression" else "aqua"
        icon_name = "scale" if model_name == "Logistic Regression" else "layers"
        cards.append(
            '<article class="feature-card">'
            '<div class="panel-head-row">'
            f'<div class="icon-badge {icon_tone}">{icon(icon_name, 22)}</div>'
            f"{model_badge}"
            "</div>"
            f'<div class="mini-kicker">Selected settings</div>'
            f"<h3>{escape(model_name)}</h3>"
            f"<p>{escape(MODEL_DESCRIPTIONS[model_name])}</p>"
            f'<div class="param-grid">{chips}</div>'
            "</article>"
        )
    return '<div class="card-grid cols-2">' + "".join(cards) + "</div>"


def render() -> None:
    bundle = get_bundle()
    dataset = bundle["dataset"]
    metrics = bundle["metrics"]
    training = bundle["training"]
    recommended = bundle["recommended_model"]
    rec_metrics = metrics[recommended]
    rec_cv = rec_metrics["cv"]
    rec_test = rec_metrics["test"]

    render_html(
        page_header(
            "Model insights",
            "Inside the numbers",
            "How do Logistic Regression and Random Forest compare on unseen passengers, what did they "
            "learn from the data, and how were they trained? Everything here comes from the saved bundle.",
        )
    )

    # ------------------------------------------------------------------
    # Recommended model spotlight
    # ------------------------------------------------------------------
    render_html(
        f"""
        <div class="insight-hero">
          <div class="insight-hero-main">
            <div class="insight-hero-icon">{icon('sparkles', 24)}</div>
            <div>
              <div class="eyebrow brass">Recommended model &middot; chosen on cross-validation F1</div>
              <h3>{escape(recommended)}</h3>
              <p>
                Selected because it earned the higher mean F1 across 5 stratified cross-validation folds.
                The 179-passenger holdout test set stays out of that choice and is reported below as an
                honest final check.
              </p>
            </div>
          </div>
          <div class="insight-hero-metric">
            <span>5-fold CV F1</span>
            <strong>{_pct(rec_cv["f1_mean"])}</strong>
            <small>&plusmn; {rec_cv["f1_std"] * 100:.1f} percentage points</small>
          </div>
        </div>
        """
    )

    render_html(
        """
        <div class="section-head compact">
          <div class="eyebrow">Scorecard</div>
          <div class="section-title" role="heading" aria-level="2">Two models, measured the same way</div>
        </div>
        """
    )
    render_html(_performance_table(bundle))
    render_html(
        '<div class="model-note" style="margin: 0.1rem 0 1.1rem 0.15rem;">'
        "<b>How to read it:</b> Precision asks how often a predicted survival was correct; recall asks "
        "how many actual survivors were found. F1 balances the two, and ROC-AUC measures ranking quality "
        "across every threshold. With only 179 test passengers, one or two people can shift a score by "
        "more than a percentage point &mdash; small gaps are not decisive."
        "</div>"
    )

    tab_performance, tab_drivers, tab_details = st.tabs(
        ["Performance", "What drives predictions", "Training details"]
    )

    # ------------------------------------------------------------------
    # Performance tab
    # ------------------------------------------------------------------
    with tab_performance:
        metric_col, roc_col = st.columns(2, gap="medium")
        with metric_col:
            with st.container(key="chart_metrics"):
                render_html(
                    '<div class="chart-title">Test-set scorecard</div>'
                    '<p class="chart-sub">Scores on the 179 held-out passengers, shown as percentages.</p>'
                )
                st.altair_chart(metric_comparison_chart(bundle), width="stretch", theme=None)

        with roc_col:
            with st.container(key="chart_roc"):
                render_html(
                    '<div class="chart-title">ROC curves</div>'
                    '<p class="chart-sub">True positive rate against false positive rate at every '
                    "probability threshold. The dashed line is random guessing.</p>"
                )
                st.altair_chart(roc_chart(bundle), width="stretch", theme=None)

        cm_lr_col, cm_rf_col = st.columns(2, gap="medium")
        with cm_lr_col:
            with st.container(key="chart_cm_lr"):
                render_html(
                    '<div class="chart-title">Logistic Regression &middot; confusion matrix</div>'
                    '<p class="chart-sub">Counts of actual versus predicted outcomes on the test set.</p>'
                )
                st.altair_chart(confusion_heatmap(bundle, "Logistic Regression"), width="stretch", theme=None)
        with cm_rf_col:
            with st.container(key="chart_cm_rf"):
                render_html(
                    '<div class="chart-title">Random Forest &middot; confusion matrix</div>'
                    '<p class="chart-sub">Counts of actual versus predicted outcomes on the test set.</p>'
                )
                st.altair_chart(confusion_heatmap(bundle, "Random Forest"), width="stretch", theme=None)

        lr_test = metrics["Logistic Regression"]["test"]
        rf_test = metrics["Random Forest"]["test"]
        lr_cv = metrics["Logistic Regression"]["cv"]
        rf_cv = metrics["Random Forest"]["cv"]
        lead_bits = []
        if lr_test["f1"] > rf_test["f1"]:
            lead_bits.append("Logistic Regression has the higher test F1")
        elif rf_test["f1"] > lr_test["f1"]:
            lead_bits.append("Random Forest has the higher test F1")
        if rf_test["roc_auc"] > lr_test["roc_auc"]:
            lead_bits.append("Random Forest ranks survivors better by ROC-AUC")
        elif lr_test["roc_auc"] > rf_test["roc_auc"]:
            lead_bits.append("Logistic Regression ranks survivors better by ROC-AUC")
        if rf_cv["f1_mean"] > lr_cv["f1_mean"]:
            lead_bits.append("Random Forest leads on cross-validation F1")
        elif lr_cv["f1_mean"] > rf_cv["f1_mean"]:
            lead_bits.append("Logistic Regression leads on cross-validation F1")
        lead_sentence = "; ".join(lead_bits) + "." if lead_bits else ""
        render_html(
            callout(
                "Different views of the same test set",
                f"{escape(lead_sentence)} CV F1 is the selection metric: Logistic Regression "
                f"{_pct(lr_cv['f1_mean'])} &plusmn; {lr_cv['f1_std'] * 100:.1f} vs Random Forest "
                f"{_pct(rf_cv['f1_mean'])} &plusmn; {rf_cv['f1_std'] * 100:.1f}. The two models also make "
                "different kinds of mistakes, which is why the confusion matrices are worth a look.",
                icon_name="info",
            )
        )

        with st.expander("What do accuracy, precision, recall, F1 and ROC-AUC mean?"):
            st.markdown(
                """
- **Accuracy** — the share of all test passengers classified correctly.
- **Precision** — of the passengers predicted to survive, the share who actually survived.
- **Recall** — of the passengers who actually survived, the share the model found.
- **F1-score** — the harmonic mean of precision and recall; the metric used to tune and select models.
- **ROC-AUC** — the probability that a randomly chosen survivor is ranked above a randomly chosen
  non-survivor. It considers every threshold, not just 50%.

All classification metrics above use a **0.50 probability threshold**: at or above 0.50 is predicted
to survive, below 0.50 is predicted not to survive.
                """
            )

    # ------------------------------------------------------------------
    # Drivers tab
    # ------------------------------------------------------------------
    with tab_drivers:
        render_html(
            callout(
                "Global patterns, not personal explanations",
                "These charts describe what each fitted model relies on across the training data. They "
                "show associations learned from 1912 passenger records &mdash; not proof that a feature "
                "causes survival or death.",
                icon_name="compass",
            )
        )

        rf_drivers = metrics["Random Forest"]["drivers"]
        rf_top = rf_drivers[:2]
        rf_note = (
            f"Largest shares in this fit: <b>{escape(rf_top[0]['label'])}</b> "
            f"({rf_top[0]['importance'] * 100:.1f}%) and <b>{escape(rf_top[1]['label'])}</b> "
            f"({rf_top[1]['importance'] * 100:.1f}%). Impurity-based importance can favour continuous "
            "features with many possible split points, so read it as a summary rather than proof of "
            "causal weight."
        )

        lr_drivers = metrics["Logistic Regression"]["drivers"]
        sex_driver = next((item for item in lr_drivers if item["feature"] == "Sex"), None)
        lr_note = ""
        if sex_driver is not None:
            lr_note = (
                "Coefficients are on the standardized feature scale used by the pipeline. Example: "
                f"being male multiplies the odds of survival by <b>{sex_driver['odds_ratio']:.2f}&times;</b> "
                "compared with being female, holding the other features constant."
            )

        rf_col, lr_col = st.columns(2, gap="medium")
        with rf_col:
            with st.container(key="chart_drivers_rf"):
                render_html(
                    '<div class="chart-title">Random Forest &middot; Feature importance</div>'
                    '<p class="chart-sub">How much each feature contributes to reducing impurity across '
                    "the forest's splits. Shares sum to 100%.</p>"
                )
                st.altair_chart(rf_importance_chart(bundle), width="stretch", theme=None)
                render_html(f'<div class="model-note">{rf_note}</div>')

        with lr_col:
            with st.container(key="chart_drivers_lr"):
                render_html(
                    '<div class="chart-title">Logistic Regression &middot; Log-odds coefficients</div>'
                    '<p class="chart-sub">Positive values push toward survival; negative values push toward '
                    "not surviving. Numeric features are standardized.</p>"
                )
                st.altair_chart(lr_coefficients_chart(bundle), width="stretch", theme=None)
                render_html(f'<div class="model-note">{lr_note}</div>')

        feature_rows = [
            ["<b>Sex (male vs female)</b>", "Recorded as female or male on the passenger list.", "Mapped to 1 (male) / 0 (female); passed through."],
            ["<b>Fare</b>", "Ticket fare in 1912 pounds sterling.", "Median-imputed, then standardized."],
            ["<b>Age</b>", "Age in years.", "Median-imputed, then standardized."],
            ["<b>Pclass</b>", "1st, 2nd or 3rd class; a proxy for socioeconomic status.", "Treated as numeric, median-imputed, standardized."],
            ["<b>FamilySize</b>", "Siblings/spouses + parents/children + 1.", "Engineered before the pipeline, then standardized."],
            ["<b>Embarked (C / Q / S)</b>", "Port of embarkation: Cherbourg, Queenstown or Southampton.", "Mode-imputed, then one-hot encoded (unknown ports ignored)."],
        ]
        render_html(
            callout(
                "The feature set behind both models",
                "Both models see the same six inputs. Derived columns use only information available on the "
                "passenger list &mdash; no names, ticket numbers or cabin assignments are used.",
                icon_name="layers",
            )
        )
        render_html(data_table(["Feature in pipeline", "What it means", "How it is prepared"], feature_rows))

    # ------------------------------------------------------------------
    # Training details tab
    # ------------------------------------------------------------------
    with tab_details:
        render_html(
            stat_grid(
                [
                    {
                        "label": "Training rows",
                        "value": f"{dataset['train_rows']:,}",
                        "helper": "80% of the 891 labelled passengers.",
                        "icon": "database",
                    },
                    {
                        "label": "Test rows",
                        "value": f"{dataset['test_rows']:,}",
                        "helper": "20% holdout, used once for final reporting.",
                        "icon": "target",
                        "tone": "brass",
                    },
                    {
                        "label": "Cross-validation",
                        "value": f"{training['cv_folds']}-fold",
                        "helper": "Stratified folds on the training split only.",
                        "icon": "layers",
                        "tone": "aqua",
                    },
                    {
                        "label": "Random state",
                        "value": str(training["random_state"]),
                        "helper": "Fixes the split, folds and Random Forest seeds.",
                        "icon": "lock",
                    },
                ],
                columns=4,
            )
        )

        render_html(
            """
            <div class="section-head compact">
              <div class="eyebrow">Tuning</div>
              <div class="section-title" role="heading" aria-level="2">Settings chosen by cross-validated grid search</div>
              <p class="section-lead">
                Each candidate configuration is scored with 5-fold stratified cross-validation on the
                training data, using F1 as the refit metric. The best configuration is then refitted on
                all training rows and evaluated once on the test set.
              </p>
            </div>
            """
        )
        render_html(_param_cards_html(bundle))

        versions = training.get("library_versions", {})
        try:
            created_label = datetime.fromisoformat(bundle["created_at"]).strftime("%d %b %Y, %H:%M UTC")
        except (ValueError, KeyError):
            created_label = str(bundle.get("created_at", "unknown"))

        render_html(
            callout(
                "Reproducible pipeline",
                "Feature engineering is shared by training and inference; imputation, scaling and one-hot "
                "encoding are fitted inside each cross-validation fold to prevent leakage. "
                f"Bundle created {escape(created_label)} with scikit-learn {escape(str(versions.get('scikit-learn', 'unknown')))}, "
                f"pandas {escape(str(versions.get('pandas', 'unknown')))}, "
                f"NumPy {escape(str(versions.get('numpy', 'unknown')))}, joblib {escape(str(versions.get('joblib', 'unknown')))}. "
                "Saved models are version-sensitive; retrain if library versions change.",
                icon_name="shield",
            )
        )
        render_html(
            callout(
                "What the models cannot do",
                "The dataset is small, historical and observational. The models do not know about cabins, "
                "names, lifeboat assignments or decisions made during the evacuation, and their "
                "probabilities are not formally calibrated. Use them to explore patterns, not to make "
                "claims about real people.",
                icon_name="info",
                tone="brass",
            )
        )
