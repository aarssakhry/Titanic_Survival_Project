"""Single-passenger prediction page."""

from __future__ import annotations

from typing import Any

import streamlit as st

from titanic.components import badge, callout, icon, page_header, render_html, section_head
from titanic.config import (
    EMBARKED_PORTS,
    INPUT_LIMITS,
    MODEL_COLORS,
    MODEL_NAMES,
)
from titanic.inference import predict_passenger
from titanic.runtime import get_bundle

STATE_KEYS = ("p_class", "p_sex", "p_age", "p_fare", "p_sibsp", "p_parch", "p_embarked")

DEFAULTS: dict[str, Any] = {
    "p_class": 1,
    "p_sex": "female",
    "p_age": 29.0,
    "p_fare": 80.0,
    "p_sibsp": 1,
    "p_parch": 0,
    "p_embarked": "S",
}

PRESETS: dict[str, dict[str, Any]] = {
    "First-class lady": {
        "p_class": 1,
        "p_sex": "female",
        "p_age": 29.0,
        "p_fare": 80.0,
        "p_sibsp": 1,
        "p_parch": 0,
        "p_embarked": "S",
    },
    "Third-class gentleman": {
        "p_class": 3,
        "p_sex": "male",
        "p_age": 25.0,
        "p_fare": 7.8,
        "p_sibsp": 0,
        "p_parch": 0,
        "p_embarked": "S",
    },
    "A contested profile": {
        "p_class": 1,
        "p_sex": "male",
        "p_age": 25.0,
        "p_fare": 8.0,
        "p_sibsp": 0,
        "p_parch": 0,
        "p_embarked": "S",
    },
}

CLASS_LABELS = {1: "First class", 2: "Second class", 3: "Third class"}
SEX_LABELS = {"female": "Female", "male": "Male"}


# ---------------------------------------------------------------------------
# Session state callbacks (run before the script body on the next rerun)
# ---------------------------------------------------------------------------
def _clear_result() -> None:
    st.session_state["prediction_result"] = None


def _apply_preset(preset_name: str) -> None:
    for key, value in PRESETS[preset_name].items():
        st.session_state[key] = value
    st.session_state["prediction_result"] = None


def _reset_form() -> None:
    for key, value in DEFAULTS.items():
        st.session_state[key] = value
    st.session_state["prediction_result"] = None


def _initialise_state() -> None:
    for key, value in DEFAULTS.items():
        if key not in st.session_state:
            st.session_state[key] = value
    if "prediction_result" not in st.session_state:
        st.session_state["prediction_result"] = None


# ---------------------------------------------------------------------------
# HTML rendering helpers
# ---------------------------------------------------------------------------
def _format_age(age: float) -> str:
    return f"{age:g} yrs"


def _format_fare(fare: float) -> str:
    return f"£{fare:,.2f}"


def _profile_strip(submitted: dict[str, Any]) -> str:
    family_size = int(submitted.get("FamilySize", int(submitted["SibSp"]) + int(submitted["Parch"]) + 1))
    party_note = "traveling alone" if family_size == 1 else f"{family_size} incl. passenger"
    chips = [
        ("Class", CLASS_LABELS.get(int(submitted["Pclass"]), str(submitted["Pclass"]))),
        ("Sex", SEX_LABELS.get(str(submitted["Sex"]), str(submitted["Sex"]))),
        ("Age", _format_age(float(submitted["Age"]))),
        ("Fare", _format_fare(float(submitted["Fare"]))),
        ("Party", party_note),
        ("Embarked", f"{EMBARKED_PORTS.get(str(submitted['Embarked']), submitted['Embarked'])} ({submitted['Embarked']})"),
    ]
    chips_html = "".join(
        f'<span class="profile-chip"><small>{label}</small>{value}</span>' for label, value in chips
    )
    return f'<div class="profile-strip">{chips_html}</div>'


def _result_card_html(model_name: str, result: dict[str, Any], recommended_model: str) -> str:
    probability = float(result["survival_probability"])
    survived = bool(result["will_survive"])
    percent = probability * 100.0
    other_percent = (1.0 - probability) * 100.0
    color = MODEL_COLORS[model_name]

    if model_name == recommended_model:
        badge_html = badge("Recommended", "gold", "sparkles")
    else:
        badge_html = badge("Comparison model", "soft")

    verdict_class = "positive" if survived else "negative"
    verdict_icon = icon("check", 14) if survived else icon("waves", 14)
    verdict_text = "Predicted to survive" if survived else "Predicted not to survive"
    if survived:
        verdict_copy = (
            "Survival probability is at or above 50%, so this model places the passenger "
            "on the survival side of its decision boundary."
        )
    else:
        verdict_copy = (
            "Survival probability is below 50%, so this model predicts the passenger did not "
            "survive. The probability still describes how close the estimate is to the boundary."
        )

    return (
        f'<div class="result-card{" recommended" if model_name == recommended_model else ""}">'
        '<div class="result-card-head">'
        f'<div><div class="mini-kicker">{"Model 01" if model_name == "Logistic Regression" else "Model 02"}</div>'
        f"<h3>{model_name}</h3></div>"
        f"{badge_html}"
        "</div>"
        '<div class="result-card-body">'
        f'<div class="gauge" style="--p: {percent:.1f}; --gauge-color: {color};">'
        '<div class="gauge-inner">'
        f"<strong>{percent:.1f}%</strong>"
        "<span>survival<br>probability</span>"
        "</div>"
        "</div>"
        '<div class="result-verdict">'
        f'<span class="verdict-pill {verdict_class}">{verdict_icon}{verdict_text}</span>'
        f"<p>{verdict_copy}</p>"
        "</div>"
        "</div>"
        '<div class="prob-legend">'
        f'<span><i class="legend-dot" style="--dot: {color};"></i>Survived <b>{percent:.1f}%</b></span>'
        f'<span><i class="legend-dot" style="--dot: #C9DCE8;"></i>Did not survive <b>{other_percent:.1f}%</b></span>'
        "</div>"
        "</div>"
    )


def _result_banner_html(result: dict[str, Any]) -> str:
    recommended_model = result["recommended_model"]
    recommended = result["recommended"]
    percent = float(recommended["survival_probability"]) * 100.0
    agree = bool(result["agree"])
    survived = bool(result["will_survive"])

    if agree and survived:
        title = "Both models predict survival."
        copy = (
            "Logistic Regression and Random Forest both place this profile above the 50% "
            "threshold. Treat the percentage as a historical estimate, not a certainty."
        )
        icon_name = "check"
        tone = ""
    elif agree and not survived:
        title = "Both models predict the passenger did not survive."
        copy = (
            "Both models place this profile below the 50% threshold. Change a detail to see "
            "how the estimate responds, and read the probabilities as historical patterns."
        )
        icon_name = "check"
        tone = ""
    else:
        lr_p = float(result["models"]["Logistic Regression"]["survival_probability"]) * 100.0
        rf_p = float(result["models"]["Random Forest"]["survival_probability"]) * 100.0
        gap = abs(lr_p - rf_p)
        title = "The models disagree on this profile."
        copy = (
            "Logistic Regression and Random Forest reach different verdicts, with survival "
            f"probabilities {gap:.1f} percentage points apart. When the models split, read both "
            "cards below and treat the single recommended estimate with extra caution."
        )
        icon_name = "split"
        tone = " split"

    return (
        f'<div class="result-banner{tone}">'
        '<div class="result-banner-main">'
        f'<div class="result-banner-icon">{icon(icon_name, 24)}</div>'
        "<div>"
        '<div class="eyebrow">Prediction result</div>'
        f"<h3>{title}</h3>"
        f"<p>{copy}</p>"
        "</div>"
        "</div>"
        '<div class="result-banner-prob">'
        "<span>Recommended estimate</span>"
        f"<strong>{percent:.1f}%</strong>"
        f"<small>{recommended_model}</small>"
        "</div>"
        "</div>"
    )


def _render_result(result: dict[str, Any]) -> None:
    render_html(
        section_head(
            "Your result",
            "What the models estimate",
            "Both models use the same passenger details and the same 50% threshold. "
            "Here is how their answers compare.",
            compact=True,
        )
    )
    render_html(_profile_strip(result["submitted"]))
    render_html(_result_banner_html(result))

    cards_html = '<div class="result-grid">' + "".join(
        _result_card_html(model_name, result["models"][model_name], result["recommended_model"])
        for model_name in MODEL_NAMES
    ) + "</div>"
    render_html(cards_html)

    if not result["agree"]:
        render_html(
            callout(
                "Why can the models disagree?",
                "Logistic Regression draws a smooth linear boundary, while Random Forest combines many "
                "non-linear splits. Some profiles &mdash; especially unusual combinations such as a "
                "first-class passenger on a very low fare &mdash; land on opposite sides of their 50% "
                "thresholds.",
                icon_name="info",
                tone="brass",
            )
        )
    else:
        render_html(
            callout(
                "What the percentage means",
                "The recommended estimate is the probability that a passenger with these "
                "characteristics survived, based on patterns in the 891-passenger training dataset. "
                "It is not a claim about any real individual.",
                icon_name="info",
            )
        )


# ---------------------------------------------------------------------------
# Page
# ---------------------------------------------------------------------------
def render() -> None:
    bundle = get_bundle()
    _initialise_state()

    render_html(
        page_header(
            "Prediction studio",
            "Chart a passenger's chances",
            "Enter a historical-style passenger profile. Logistic Regression and Random Forest "
            "will each estimate survival probability, and you can compare their answers side by side.",
        )
    )

    form_col, side_col = st.columns([1.55, 1.0], gap="large")

    with form_col:
        with st.container(key="predict_form"):
            render_html(
                """
                <div class="panel-head-row">
                  <div class="panel-head">
                    <div class="eyebrow">Passenger manifest</div>
                    <h3>Tell us about the traveller</h3>
                    <p>All fields describe conditions aboard the RMS Titanic in April 1912.</p>
                  </div>
                </div>
                <div class="form-section-label">Voyage details</div>
                """
            )

            p_class = st.segmented_control(
                "Passenger class",
                options=[1, 2, 3],
                format_func=lambda value: CLASS_LABELS.get(int(value), str(value)),
                key="p_class",
                required=True,
                on_change=_clear_result,
                width="stretch",
            )

            row_sex_port = st.columns([1.0, 1.08], gap="medium")
            with row_sex_port[0]:
                p_sex = st.segmented_control(
                    "Sex",
                    options=["female", "male"],
                    format_func=lambda value: SEX_LABELS.get(str(value), str(value)),
                    key="p_sex",
                    required=True,
                    on_change=_clear_result,
                    width="stretch",
                )
            with row_sex_port[1]:
                p_embarked = st.selectbox(
                    "Port of embarkation",
                    options=["S", "C", "Q"],
                    format_func=lambda code: f"{EMBARKED_PORTS[code]} ({code})",
                    key="p_embarked",
                    on_change=_clear_result,
                )

            row_age_fare = st.columns(2, gap="medium")
            with row_age_fare[0]:
                p_age = st.number_input(
                    "Age",
                    min_value=float(INPUT_LIMITS["Age"]["min"]),
                    max_value=float(INPUT_LIMITS["Age"]["max"]),
                    step=1.0,
                    format="%.1f",
                    key="p_age",
                    on_change=_clear_result,
                    help="Age in years. Historical passengers ranged from under 1 to 80.",
                )
            with row_age_fare[1]:
                p_fare = st.number_input(
                    "Ticket fare (£)",
                    min_value=float(INPUT_LIMITS["Fare"]["min"]),
                    max_value=float(INPUT_LIMITS["Fare"]["max"]),
                    step=1.0,
                    format="%.2f",
                    key="p_fare",
                    on_change=_clear_result,
                    help="Fare in 1912 pounds sterling. Most training fares were below £100.",
                )

            render_html('<div class="form-section-label">Travelling party</div>')

            row_family = st.columns(2, gap="medium")
            with row_family[0]:
                p_sibsp = st.number_input(
                    "Siblings / spouses aboard",
                    min_value=int(INPUT_LIMITS["SibSp"]["min"]),
                    max_value=int(INPUT_LIMITS["SibSp"]["max"]),
                    step=1,
                    key="p_sibsp",
                    on_change=_clear_result,
                    help="Brothers, sisters, husbands or wives also travelling on the Titanic.",
                )
            with row_family[1]:
                p_parch = st.number_input(
                    "Parents / children aboard",
                    min_value=int(INPUT_LIMITS["Parch"]["min"]),
                    max_value=int(INPUT_LIMITS["Parch"]["max"]),
                    step=1,
                    key="p_parch",
                    on_change=_clear_result,
                    help="Mothers, fathers, sons or daughters also travelling on the Titanic.",
                )

            family_size = int(p_sibsp) + int(p_parch) + 1
            render_html(
                '<div class="party-summary">'
                f"{icon('users', 17)}"
                f"<span><b>Party of {family_size}</b> &nbsp;&middot;&nbsp; {int(p_sibsp)} siblings/spouses "
                f"+ {int(p_parch)} parents/children + the passenger &nbsp;=&nbsp; <b>FamilySize {family_size}</b></span>"
                "</div>"
            )

            action_predict, action_reset = st.columns([1.4, 1.0], gap="small")
            with action_predict:
                predict_clicked = st.button(
                    "Predict survival",
                    type="primary",
                    icon=":material/online_prediction:",
                    key="predict_submit",
                    width="stretch",
                )
            with action_reset:
                st.button(
                    "Reset",
                    type="secondary",
                    icon=":material/restart_alt:",
                    on_click=_reset_form,
                    key="predict_reset",
                    width="stretch",
                )

            if predict_clicked:
                passenger = {
                    "Pclass": p_class,
                    "Sex": p_sex,
                    "Age": p_age,
                    "Fare": p_fare,
                    "SibSp": p_sibsp,
                    "Parch": p_parch,
                    "Embarked": p_embarked,
                }
                try:
                    st.session_state["prediction_result"] = predict_passenger(bundle, passenger)
                except ValueError as exc:
                    st.session_state["prediction_result"] = None
                    st.error(f"Please check the passenger details: {exc}")

    with side_col:
        with st.container(key="preset_card"):
            render_html(
                """
                <div class="panel-head">
                  <div class="eyebrow">Quick start</div>
                  <h3>Try a passenger profile</h3>
                  <p>Load an example into the manifest, then adjust any detail before predicting.</p>
                </div>
                """
            )
            preset_icons = {
                "First-class lady": ":material/diamond:",
                "Third-class gentleman": ":material/sailing:",
                "A contested profile": ":material/compare_arrows:",
            }
            for preset_name in PRESETS:
                st.button(
                    preset_name,
                    icon=preset_icons[preset_name],
                    key=f"preset_{preset_name.lower().replace(' ', '_').replace('-', '')}",
                    on_click=_apply_preset,
                    args=(preset_name,),
                    width="stretch",
                )
            render_html(
                '<div class="preset-description"><b>First-class lady</b> and <b>third-class gentleman</b> '
                "show clear-cut estimates. The <b>contested profile</b> (first-class man, 25, alone, £8 fare) "
                "is built to split the two models. Illustrative profiles, not named passengers.</div>"
            )

        render_html("<div style='height: 0.7rem;'></div>")

        with st.container(key="guide_card"):
            render_html(
                """
                <div class="panel-head">
                  <div class="eyebrow">Reading the result</div>
                  <h3>How to read the estimate</h3>
                </div>
                <ul class="helper-list">
                  <li><b>50% is the threshold.</b> At or above it, the model predicts survival; below it,
                  it predicts the passenger did not survive.</li>
                  <li><b>Recommended model</b> is chosen by 5-fold cross-validation F1, not by peeking
                  at the held-out test set.</li>
                  <li><b>Educational estimate.</b> It reflects historical patterns and is not a claim
                  about any real person.</li>
                </ul>
                """
            )

    result = st.session_state.get("prediction_result")
    if result is not None:
        _render_result(result)
