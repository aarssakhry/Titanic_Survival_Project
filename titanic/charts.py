"""Altair charts styled to match the ocean-blue visual system.

All functions return self-contained Altair chart objects built from the bundle,
so the app never needs the raw dataset at runtime. Render them with
``st.altair_chart(chart, width="stretch", theme=None)``.
"""

from __future__ import annotations

from typing import Any, Sequence

import altair as alt
import pandas as pd

from .config import MODEL_COLORS, MODEL_NAMES

FONT = "Segoe UI, Arial, sans-serif"
INK = "#0B2239"
INK_SOFT = "#3F5B73"
MUTED = "#6B8298"
AXIS_LINE = "rgba(15, 76, 129, 0.20)"
GRID_LINE = "rgba(15, 76, 129, 0.085)"
POSITIVE = "#1F6FB5"
NEGATIVE = "#C28A45"

_METRIC_SPECS = [
    ("Accuracy", "accuracy"),
    ("Precision", "precision"),
    ("Recall", "recall"),
    ("F1", "f1"),
    ("ROC-AUC", "roc_auc"),
]


def _finish(chart: alt.TopLevelMixin, *, height: int = 300) -> alt.TopLevelMixin:
    """Apply consistent typography, axes and spacing to a chart."""

    return (
        chart.properties(height=height, background="transparent")
        .configure_view(strokeOpacity=0)
        .configure_axis(
            labelColor=MUTED,
            titleColor=INK_SOFT,
            domainColor=AXIS_LINE,
            tickColor=AXIS_LINE,
            gridColor=GRID_LINE,
            labelFont=FONT,
            titleFont=FONT,
            labelFontSize=12,
            titleFontSize=12,
            titleFontWeight=600,
            titlePadding=12,
            labelPadding=6,
        )
        .configure_legend(
            labelColor=INK_SOFT,
            titleColor=INK_SOFT,
            labelFont=FONT,
            titleFont=FONT,
            labelFontSize=12,
            titleFontSize=12,
            orient="top",
            direction="horizontal",
            symbolType="square",
            offset=10,
            padding=4,
            columnPadding=18,
        )
        .configure_title(
            font=FONT,
            color=INK,
            fontSize=14,
            fontWeight=600,
            anchor="start",
            offset=14,
        )
    )


def metric_comparison_chart(bundle: dict[str, Any]) -> alt.TopLevelMixin:
    """Grouped bars comparing held-out test metrics for both models."""

    rows = []
    for model_name in MODEL_NAMES:
        test = bundle["metrics"][model_name]["test"]
        for label, key in _METRIC_SPECS:
            rows.append(
                {
                    "Metric": label,
                    "Model": model_name,
                    "Score": round(float(test[key]) * 100.0, 2),
                }
            )
    frame = pd.DataFrame(rows)
    metric_order = [label for label, _ in _METRIC_SPECS]

    base = alt.Chart(frame).encode(
        x=alt.X(
            "Metric:N",
            title=None,
            sort=metric_order,
            axis=alt.Axis(labelAngle=0, labelFontWeight=600, labelColor=INK_SOFT, grid=False),
        ),
        xOffset=alt.XOffset("Model:N", sort=list(MODEL_NAMES)),
        y=alt.Y(
            "Score:Q",
            title="Score (%)",
            scale=alt.Scale(domain=[0, 100]),
            axis=alt.Axis(values=[0, 25, 50, 75, 100]),
        ),
        tooltip=[
            alt.Tooltip("Model:N", title="Model"),
            alt.Tooltip("Metric:N", title="Metric"),
            alt.Tooltip("Score:Q", title="Test score (%)", format=".1f"),
        ],
    )

    bars = base.mark_bar(
        width=24,
        cornerRadiusTopLeft=6,
        cornerRadiusTopRight=6,
    ).encode(
        color=alt.Color(
            "Model:N",
            scale=alt.Scale(domain=list(MODEL_NAMES), range=[MODEL_COLORS[name] for name in MODEL_NAMES]),
            legend=alt.Legend(title=None),
        )
    )

    labels = base.mark_text(dy=-7, fontSize=9, fontWeight=700, color=INK_SOFT).encode(
        text=alt.Text("Score:Q", format=".1f")
    )

    return _finish(bars + labels, height=315)


def roc_chart(bundle: dict[str, Any]) -> alt.TopLevelMixin:
    """ROC curves for both models with AUC values in the legend."""

    rows = []
    series_colors: dict[str, str] = {}
    series_domain: list[str] = []
    for model_name in MODEL_NAMES:
        metrics = bundle["metrics"][model_name]
        auc = float(metrics["test"]["roc_auc"])
        series = f"{model_name} · AUC {auc:.2f}"
        series_domain.append(series)
        series_colors[series] = MODEL_COLORS[model_name]
        for fpr, tpr in zip(metrics["roc_curve"]["fpr"], metrics["roc_curve"]["tpr"]):
            rows.append({"Series": series, "FPR": float(fpr), "TPR": float(tpr)})

    frame = pd.DataFrame(rows)
    diagonal = pd.DataFrame({"FPR": [0.0, 1.0], "TPR": [0.0, 1.0]})

    lines = (
        alt.Chart(frame)
        .mark_line(strokeWidth=2.6, interpolate="monotone")
        .encode(
            x=alt.X(
                "FPR:Q",
                title="False positive rate",
                scale=alt.Scale(domain=[0, 1]),
                axis=alt.Axis(format=".0%", values=[0, 0.25, 0.5, 0.75, 1]),
            ),
            y=alt.Y(
                "TPR:Q",
                title="True positive rate",
                scale=alt.Scale(domain=[0, 1.02]),
                axis=alt.Axis(format=".0%", values=[0, 0.25, 0.5, 0.75, 1]),
            ),
            color=alt.Color(
                "Series:N",
                scale=alt.Scale(domain=series_domain, range=[series_colors[s] for s in series_domain]),
                legend=alt.Legend(title=None),
            ),
            order=alt.Order("Series:N"),
            tooltip=[
                alt.Tooltip("Series:N", title="Model"),
                alt.Tooltip("FPR:Q", title="False positive rate", format=".1%"),
                alt.Tooltip("TPR:Q", title="True positive rate", format=".1%"),
            ],
        )
    )

    chance = (
        alt.Chart(diagonal)
        .mark_line(strokeDash=[5, 5], strokeWidth=1.4, color="#9FB7C9")
        .encode(x="FPR:Q", y="TPR:Q")
    )

    return _finish(alt.layer(chance, lines), height=325)


def confusion_heatmap(bundle: dict[str, Any], model_name: str) -> alt.TopLevelMixin:
    """2x2 confusion matrix heatmap for one model."""

    matrix = bundle["metrics"][model_name]["confusion_matrix"]
    labels = ["Did not survive", "Survived"]
    counts = [
        [int(matrix["tn"]), int(matrix["fp"])],
        [int(matrix["fn"]), int(matrix["tp"])],
    ]
    rows = [
        {"Actual": labels[row], "Predicted": labels[col], "Passengers": counts[row][col]}
        for row in range(2)
        for col in range(2)
    ]
    frame = pd.DataFrame(rows)
    max_count = max(max(row) for row in counts) or 1

    base = alt.Chart(frame).encode(
        x=alt.X(
            "Predicted:N",
            title="Predicted",
            sort=labels,
            axis=alt.Axis(labelAngle=0, labelFontWeight=600, labelColor=INK_SOFT, titleAnchor="start", titlePadding=14),
        ),
        y=alt.Y(
            "Actual:N",
            title="Actual",
            sort=labels,
            axis=alt.Axis(labelFontWeight=600, labelColor=INK_SOFT, titlePadding=10),
        ),
    )

    rects = base.mark_rect(cornerRadius=9, stroke="#FFFFFF", strokeWidth=3).encode(
        color=alt.Color(
            "Passengers:Q",
            scale=alt.Scale(domain=[0, max_count], range=["#E7F3FA", "#7BC9DD", "#0F4C81"]),
            legend=None,
        ),
        tooltip=[
            alt.Tooltip("Actual:N", title="Actual"),
            alt.Tooltip("Predicted:N", title="Predicted"),
            alt.Tooltip("Passengers:Q", title="Passengers", format="d"),
        ],
    )

    text = base.mark_text(font=FONT, fontSize=19, fontWeight=700).encode(
        text=alt.Text("Passengers:Q", format="d"),
        color=alt.condition(
            alt.datum.Passengers > max_count * 0.55,
            alt.value("#FFFFFF"),
            alt.value("#0B2B4A"),
        ),
    )

    return _finish(rects + text, height=195)


def rf_importance_chart(bundle: dict[str, Any]) -> alt.TopLevelMixin:
    """Horizontal bars for Random Forest impurity-based feature importance."""

    drivers = bundle["metrics"]["Random Forest"]["drivers"]
    rows = [
        {
            "Feature": item["label"],
            "Share": round(float(item["importance"]) * 100.0, 2),
            "Importance": float(item["importance"]),
        }
        for item in drivers
    ]
    frame = pd.DataFrame(rows)
    max_share = float(frame["Share"].max()) or 10.0

    base = alt.Chart(frame).encode(
        x=alt.X(
            "Share:Q",
            title="Share of importance (%)",
            scale=alt.Scale(domain=[0, max_share * 1.22]),
            axis=alt.Axis(values=[0, round(max_share / 2, 0), round(max_share, 0)]),
        ),
        y=alt.Y(
            "Feature:N",
            title=None,
            sort="-x",
            axis=alt.Axis(labelFontWeight=600, labelColor=INK_SOFT, labelLimit=190),
        ),
        tooltip=[
            alt.Tooltip("Feature:N", title="Feature"),
            alt.Tooltip("Share:Q", title="Importance share (%)", format=".1f"),
        ],
    )

    bars = base.mark_bar(height=20, cornerRadiusEnd=6).encode(
        color=alt.Color(
            "Share:Q",
            scale=alt.Scale(range=["#9CDDE8", "#1F78BD", "#0F4C81"]),
            legend=None,
        )
    )
    labels = base.mark_text(align="left", dx=6, fontSize=11, fontWeight=700, color=INK_SOFT).encode(
        text=alt.Text("Share:Q", format=".1f")
    )

    return _finish(bars + labels, height=300)


def lr_coefficients_chart(bundle: dict[str, Any]) -> alt.TopLevelMixin:
    """Diverging log-odds coefficients for Logistic Regression."""

    drivers = bundle["metrics"]["Logistic Regression"]["drivers"]
    frame = pd.DataFrame(
        [
            {
                "Feature": item["label"],
                "Coefficient": round(float(item["coefficient"]), 3),
                "OddsRatio": round(float(item["odds_ratio"]), 3),
                "Direction": (
                    "Toward survival"
                    if float(item["coefficient"]) >= 0
                    else "Toward not surviving"
                ),
            }
            for item in drivers
        ]
    )
    max_abs = float(frame["Coefficient"].abs().max()) * 1.25 or 1.0

    base = alt.Chart(frame).encode(
        x=alt.X(
            "Coefficient:Q",
            title="Standardized log-odds coefficient",
            scale=alt.Scale(domain=[-max_abs, max_abs]),
            axis=alt.Axis(values=[-round(max_abs * 0.8, 1), 0, round(max_abs * 0.8, 1)]),
        ),
        y=alt.Y(
            "Feature:N",
            title=None,
            sort="-x",
            axis=alt.Axis(labelFontWeight=600, labelColor=INK_SOFT, labelLimit=190),
        ),
        tooltip=[
            alt.Tooltip("Feature:N", title="Feature"),
            alt.Tooltip("Coefficient:Q", title="Coefficient (log-odds)", format="+.2f"),
            alt.Tooltip("OddsRatio:Q", title="Odds ratio", format=".2f"),
            alt.Tooltip("Direction:N", title="Direction"),
        ],
    )

    bars = base.mark_bar(height=20, cornerRadiusEnd=5).encode(
        color=alt.Color(
            "Direction:N",
            scale=alt.Scale(
                domain=["Toward survival", "Toward not surviving"],
                range=[POSITIVE, NEGATIVE],
            ),
            legend=alt.Legend(title=None),
        )
    )

    zero_line = (
        alt.Chart(pd.DataFrame({"Zero": [0.0]}))
        .mark_rule(color="#8FA9BD", strokeDash=[4, 4], strokeWidth=1.2)
        .encode(x="Zero:Q")
    )

    return _finish(alt.layer(zero_line, bars), height=300)


def dataset_survival_chart(
    rows: Sequence[dict[str, Any]],
    *,
    key: str,
    order: Sequence[str],
    colors: Sequence[str],
    label_map: dict[Any, str],
) -> alt.TopLevelMixin:
    """Bar chart of historical survival rate by a passenger grouping."""

    records = []
    for item in rows:
        raw_key = item[key]
        label = label_map.get(raw_key, str(raw_key))
        rate = float(item["survival_rate"]) * 100.0
        records.append(
            {
                "Group": label,
                "SurvivalRate": round(rate, 2),
                "RateLabel": f"{rate:.1f}%",
                "Passengers": int(item["passengers"]),
                "Survived": int(item["survived"]),
            }
        )
    frame = pd.DataFrame(records)

    base = alt.Chart(frame).encode(
        x=alt.X(
            "Group:N",
            title=None,
            sort=list(order),
            axis=alt.Axis(labelAngle=0, labelFontWeight=700, labelColor=INK_SOFT, grid=False),
        ),
        y=alt.Y(
            "SurvivalRate:Q",
            title="Survival rate (%)",
            scale=alt.Scale(domain=[0, 100]),
            axis=alt.Axis(values=[0, 25, 50, 75, 100]),
        ),
        tooltip=[
            alt.Tooltip("Group:N", title="Group"),
            alt.Tooltip("SurvivalRate:Q", title="Survival rate (%)", format=".1f"),
            alt.Tooltip("Passengers:Q", title="Passengers", format="d"),
            alt.Tooltip("Survived:Q", title="Survived", format="d"),
        ],
    )

    bars = base.mark_bar(width=58, cornerRadiusTopLeft=8, cornerRadiusTopRight=8).encode(
        color=alt.Color(
            "Group:N",
            scale=alt.Scale(domain=list(order), range=list(colors)),
            legend=None,
        )
    )
    labels = base.mark_text(dy=-8, fontSize=12, fontWeight=700, color=INK_SOFT).encode(
        text=alt.Text("RateLabel:N")
    )

    return _finish(bars + labels, height=265)


__all__ = [
    "confusion_heatmap",
    "dataset_survival_chart",
    "lr_coefficients_chart",
    "metric_comparison_chart",
    "rf_importance_chart",
    "roc_chart",
]
