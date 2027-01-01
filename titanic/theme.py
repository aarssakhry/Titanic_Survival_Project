"""Ocean-blue visual system for the single-page Streamlit app.

All selectors target stable Streamlit ``data-testid`` attributes or classes
created through ``st.container(key=...)`` (``.st-key-<key>``). Custom markup
uses the component classes emitted by :mod:`titanic.components` and
:mod:`views.predict`.
"""

from __future__ import annotations

import streamlit as st

PALETTE = {
    "navy_950": "#061A2E",
    "navy_900": "#071C33",
    "navy_800": "#0B2A49",
    "ocean_700": "#0F4C81",
    "ocean_600": "#1463A3",
    "ocean_500": "#1F78BD",
    "aqua_400": "#5CC8D7",
    "aqua_300": "#86DCE8",
    "ice_100": "#EAF6FC",
    "ink": "#0B2239",
    "ink_soft": "#3F5B73",
    "muted": "#6B8298",
    "brass": "#C79A4E",
}

_CSS = r"""
/* ==========================================================================
   Design tokens
   ========================================================================== */
:root {
  --navy-950: #061A2E;
  --navy-900: #071C33;
  --navy-800: #0B2A49;
  --ocean-700: #0F4C81;
  --ocean-600: #1463A3;
  --ocean-500: #1F78BD;
  --aqua-400: #5CC8D7;
  --aqua-300: #86DCE8;
  --aqua-200: #B9EBF2;
  --ice-200: #D7ECF8;
  --ice-100: #EAF6FC;
  --ice-50: #F5FAFD;
  --ink: #0B2239;
  --ink-soft: #3F5B73;
  --muted: #6B8298;
  --brass: #C79A4E;
  --brass-dark: #94651F;
  --brass-soft: #F8EFDF;
  --line: rgba(15, 76, 129, 0.11);
  --line-strong: rgba(15, 76, 129, 0.18);
  --shadow-soft: 0 14px 34px rgba(7, 28, 51, 0.055);
  --shadow-card: 0 18px 48px rgba(7, 28, 51, 0.075);
  --font-sans: "Segoe UI", "Avenir Next", "Helvetica Neue", Arial, sans-serif;
  --font-display: "Iowan Old Style", "Palatino Linotype", "Book Antiqua", Palatino, Georgia, serif;
  --radius-card: 24px;
}

/* ==========================================================================
   App shell and background
   ========================================================================== */
html {
  scroll-behavior: smooth;
}

.stApp {
  font-family: var(--font-sans);
  color: var(--ink);
  background:
    radial-gradient(980px 520px at 88% -8%, rgba(92, 200, 215, 0.20), transparent 62%),
    radial-gradient(820px 480px at -4% 4%, rgba(15, 76, 129, 0.10), transparent 58%),
    linear-gradient(180deg, #F7FBFE 0%, #EEF7FC 52%, #EAF4FB 100%);
  background-attachment: fixed;
}

[data-testid="stAppViewContainer"],
[data-testid="stMain"] {
  background: transparent;
}

[data-testid="stMainBlockContainer"],
.stMainBlockContainer,
.block-container {
  max-width: 1240px;
  padding: 3.15rem 2.4rem 1.6rem 2.4rem;
}

header[data-testid="stHeader"] {
  height: 2.75rem;
  background: rgba(244, 249, 253, 0.86);
  -webkit-backdrop-filter: blur(14px);
  backdrop-filter: blur(14px);
  border-bottom: 1px solid rgba(15, 76, 129, 0.06);
}

[data-testid="stToolbar"] {
  right: 0.85rem;
  top: 0.45rem;
}

[data-testid="stHeader"] [data-testid="stToolbar"] {
  color: var(--ink-soft);
}

[data-testid="stDecoration"],
[data-testid="stStatusWidget"] {
  display: none;
}

/* ==========================================================================
   Sidebar: brand, model status and educational note
   ========================================================================== */
section[data-testid="stSidebar"] {
  background:
    radial-gradient(320px 260px at 12% 0%, rgba(92, 200, 215, 0.22), transparent 65%),
    radial-gradient(360px 360px at 110% 105%, rgba(31, 120, 189, 0.40), transparent 70%),
    linear-gradient(180deg, #061A2E 0%, #08233F 46%, #0B3154 100%);
  border-right: 1px solid rgba(255, 255, 255, 0.06);
  box-shadow: 18px 0 50px rgba(7, 28, 51, 0.10);
}

section[data-testid="stSidebar"] > div {
  background: transparent;
}

[data-testid="stSidebarHeader"] {
  padding: 1.55rem 1.15rem 0.7rem 1.25rem;
}

[data-testid="stSidebarHeader"] img {
  max-width: 232px;
  height: auto;
}

[data-testid="stSidebarContent"] {
  padding-left: 0.55rem;
  padding-right: 0.55rem;
}

[data-testid="stSidebarCollapseButton"] button,
[data-testid="stSidebarCollapsedControl"] button {
  color: #DCEEF9;
}

[data-testid="stSidebarCollapsedControl"] {
  color: var(--ocean-700);
}

.side-status {
  margin: 1.05rem 0.55rem 0;
  padding: 1rem 1rem 0.95rem;
  border-radius: 17px;
  background: rgba(255, 255, 255, 0.065);
  border: 1px solid rgba(255, 255, 255, 0.09);
  color: #D9EDF9;
  font-family: var(--font-sans);
}

.side-status-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.5rem;
}

.side-eyebrow {
  font-size: 0.63rem;
  font-weight: 700;
  letter-spacing: 0.15em;
  text-transform: uppercase;
  color: #7CD9E6;
}

.side-live {
  display: inline-flex;
  align-items: center;
  gap: 0.38rem;
  font-size: 0.66rem;
  font-weight: 600;
  letter-spacing: 0.04em;
  color: #9BE7D2;
}

.side-live-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #6FE0C2;
  box-shadow: 0 0 0 4px rgba(111, 224, 194, 0.12);
}

.side-model {
  font-family: var(--font-display);
  font-size: 1.18rem;
  font-weight: 700;
  color: #FFFFFF;
  margin: 0.38rem 0 0.6rem;
  line-height: 1.2;
}

.side-row {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 0.6rem;
  padding: 0.33rem 0;
  border-top: 1px solid rgba(255, 255, 255, 0.07);
  font-size: 0.76rem;
  color: #A9C9DF;
}

.side-row b {
  color: #FFFFFF;
  font-weight: 600;
  font-variant-numeric: tabular-nums;
}

.side-note {
  margin: 1.1rem 0.7rem 0;
  font-family: var(--font-sans);
  font-size: 0.7rem;
  line-height: 1.6;
  letter-spacing: 0.01em;
  color: rgba(190, 220, 239, 0.62);
}

/* ==========================================================================
   Typography helpers
   ========================================================================== */
.eyebrow {
  display: inline-flex;
  align-items: center;
  gap: 0.62rem;
  font-family: var(--font-sans);
  font-size: 0.69rem;
  font-weight: 700;
  letter-spacing: 0.155em;
  text-transform: uppercase;
  color: var(--ocean-600);
}

.eyebrow::before {
  content: "";
  width: 24px;
  height: 1.5px;
  border-radius: 2px;
  background: linear-gradient(90deg, var(--aqua-400), var(--ocean-500));
}

.eyebrow.no-line::before {
  display: none;
}

.eyebrow.light {
  color: var(--aqua-300);
}

.page-head {
  margin: 0.15rem 0 1.65rem 0;
  max-width: 860px;
}

.page-head .page-title {
  display: block;
  font-family: var(--font-display);
  font-size: clamp(2.15rem, 3.3vw, 3.05rem);
  line-height: 1.07;
  letter-spacing: -0.02em;
  font-weight: 700;
  color: var(--navy-900);
  margin: 0.55rem 0 0.65rem 0;
  padding: 0;
}

.page-head .page-sub {
  margin: 0;
  max-width: 760px;
  font-family: var(--font-sans);
  font-size: 1.01rem;
  line-height: 1.68;
  color: var(--ink-soft);
}

.section-head {
  margin: 2.45rem 0 1.05rem 0;
  max-width: 780px;
}

.section-head.compact {
  margin-top: 1.9rem;
}

.section-title {
  display: block;
  font-family: var(--font-display);
  font-size: clamp(1.62rem, 2.45vw, 2.12rem);
  line-height: 1.14;
  letter-spacing: -0.018em;
  font-weight: 700;
  color: var(--navy-900);
  margin: 0.48rem 0 0.45rem 0;
}

.section-lead {
  margin: 0;
  font-family: var(--font-sans);
  font-size: 0.95rem;
  line-height: 1.68;
  color: var(--ink-soft);
  max-width: 700px;
}

.panel-head {
  margin-bottom: 1rem;
}

.panel-head h3 {
  font-family: var(--font-display);
  font-size: 1.42rem;
  font-weight: 700;
  letter-spacing: -0.012em;
  color: var(--navy-900);
  margin: 0.3rem 0 0.3rem 0;
}

.panel-head p {
  margin: 0;
  font-family: var(--font-sans);
  font-size: 0.86rem;
  line-height: 1.58;
  color: var(--ink-soft);
}

.panel-head-row {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 1rem;
  margin-bottom: 1rem;
}

.panel-head-row .panel-head {
  margin-bottom: 0;
}

.mini-kicker {
  font-size: 0.64rem;
  font-weight: 700;
  letter-spacing: 0.145em;
  text-transform: uppercase;
  color: var(--ocean-600);
  margin-bottom: 0.34rem;
}

/* ==========================================================================
   Keyed container cards
   ========================================================================== */
.st-key-predict_form,
.st-key-preset_card,
.st-key-guide_card {
  border-radius: var(--radius-card);
  border: 1px solid var(--line);
  background: rgba(255, 255, 255, 0.88);
  box-shadow: var(--shadow-soft);
  backdrop-filter: blur(8px);
}

.st-key-predict_form {
  padding: 1.5rem 1.55rem 1.55rem 1.55rem;
}

.st-key-preset_card {
  padding: 1.35rem 1.45rem 1.3rem 1.45rem;
}

.st-key-guide_card {
  padding: 1.25rem 1.45rem 1.25rem 1.45rem;
}

/* ==========================================================================
   Native Streamlit widgets
   ========================================================================== */
[data-testid="stWidgetLabel"] p,
[data-testid="stWidgetLabel"] label p {
  font-family: var(--font-sans);
  font-size: 0.8rem;
  font-weight: 600;
  letter-spacing: 0.012em;
  color: var(--navy-800);
}

/* Buttons */
.stButton > button {
  min-height: 2.72rem;
  padding: 0.58rem 1.18rem;
  border-radius: 999px;
  font-family: var(--font-sans);
  font-size: 0.88rem;
  font-weight: 600;
  letter-spacing: 0.005em;
  transition: transform 160ms ease, box-shadow 160ms ease, background 160ms ease, border-color 160ms ease;
}

.stButton > button:focus-visible {
  outline: 2px solid var(--aqua-400);
  outline-offset: 2px;
}

.stButton > button[kind="primary"],
.stButton > button[data-testid="stBaseButton-primary"] {
  background: linear-gradient(135deg, #0F4C81 0%, #1C70B4 100%);
  color: #FFFFFF;
  border: 1px solid rgba(255, 255, 255, 0.14);
  box-shadow: 0 11px 24px rgba(15, 76, 129, 0.24);
}

.stButton > button[kind="primary"]:hover,
.stButton > button[data-testid="stBaseButton-primary"]:hover {
  background: linear-gradient(135deg, #0D4474 0%, #1A68A8 100%);
  color: #FFFFFF;
  transform: translateY(-1px);
  box-shadow: 0 15px 28px rgba(15, 76, 129, 0.28);
}

.stButton > button[kind="secondary"],
.stButton > button[data-testid="stBaseButton-secondary"] {
  background: rgba(255, 255, 255, 0.85);
  color: var(--navy-800);
  border: 1px solid rgba(15, 76, 129, 0.17);
  box-shadow: 0 6px 16px rgba(7, 28, 51, 0.04);
}

.stButton > button[kind="secondary"]:hover,
.stButton > button[data-testid="stBaseButton-secondary"]:hover {
  background: #FFFFFF;
  color: var(--ocean-700);
  border-color: rgba(31, 120, 189, 0.36);
  transform: translateY(-1px);
  box-shadow: 0 9px 20px rgba(7, 28, 51, 0.08);
}

.stButton > button p {
  color: inherit;
  font-family: var(--font-sans);
}

/* Number / select / segmented inputs inside the manifest card */
.st-key-predict_form [data-baseweb="input"],
.st-key-predict_form [data-baseweb="select"] > div {
  min-height: 2.85rem;
  border-radius: 13px !important;
  border-color: rgba(15, 76, 129, 0.15) !important;
  background: #F7FBFE !important;
  box-shadow: none !important;
  transition: border-color 160ms ease, box-shadow 160ms ease, background 160ms ease;
}

.st-key-predict_form [data-baseweb="input"]:focus-within,
.st-key-predict_form [data-baseweb="select"] > div:focus-within {
  border-color: var(--ocean-500) !important;
  background: #FFFFFF !important;
  box-shadow: 0 0 0 3px rgba(31, 120, 189, 0.12) !important;
}

.st-key-predict_form [data-baseweb="input"] input {
  font-weight: 600;
  color: var(--navy-900);
  font-variant-numeric: tabular-nums;
}

.st-key-predict_form [data-baseweb="select"] span {
  font-weight: 600;
  color: var(--navy-900);
}

[data-testid="stNumberInput"] button {
  background: transparent;
  color: var(--ocean-700);
}

.st-key-predict_form [data-testid="stSegmentedControl"] {
  width: 100%;
}

.st-key-predict_form [data-testid="stSegmentedControl"] > div {
  display: flex;
  width: 100%;
  gap: 0.35rem;
  padding: 0.3rem;
  border-radius: 14px;
  background: #EEF7FC;
  border: 1px solid rgba(15, 76, 129, 0.10);
}

.st-key-predict_form [data-testid="stSegmentedControl"] button {
  flex: 1 1 0;
  min-height: 2.25rem;
  border-radius: 10px !important;
  border: 1px solid transparent !important;
  background: transparent !important;
  color: var(--ink-soft) !important;
  font-weight: 600;
  font-size: 0.84rem;
  box-shadow: none !important;
}

.st-key-predict_form [data-testid="stSegmentedControl"] button:hover {
  background: rgba(255, 255, 255, 0.65) !important;
  color: var(--ocean-700) !important;
}

.st-key-predict_form [data-testid="stSegmentedControl"] button[aria-checked="true"],
.st-key-predict_form [data-testid="stSegmentedControl"] button[aria-selected="true"],
.st-key-predict_form [data-testid="stSegmentedControl"] button[kind="segmented_controlActive"] {
  background: #FFFFFF !important;
  color: var(--ocean-700) !important;
  border-color: rgba(15, 76, 129, 0.12) !important;
  box-shadow: 0 6px 14px rgba(7, 28, 51, 0.08) !important;
}

.st-key-predict_form [data-testid="stSegmentedControl"] button p {
  font-weight: 600;
  color: inherit;
}

/* Alerts */
[data-testid="stAlert"] {
  border-radius: 15px;
}

/* ==========================================================================
   Passenger manifest card
   ========================================================================== */
.form-section-label {
  display: flex;
  align-items: center;
  gap: 0.55rem;
  margin: 0.3rem 0 0.2rem 0;
  font-size: 0.65rem;
  font-weight: 700;
  letter-spacing: 0.145em;
  text-transform: uppercase;
  color: var(--muted);
}

.form-section-label::after {
  content: "";
  height: 1px;
  flex: 1;
  background: linear-gradient(90deg, var(--line-strong), transparent);
}

.party-summary {
  display: flex;
  align-items: center;
  gap: 0.7rem;
  margin: 0.15rem 0 0.25rem 0;
  padding: 0.7rem 0.85rem;
  border-radius: 13px;
  background: rgba(234, 246, 252, 0.75);
  border: 1px solid rgba(31, 120, 189, 0.10);
  color: var(--ink-soft);
  font-size: 0.8rem;
  line-height: 1.5;
}

.party-summary b {
  color: var(--navy-900);
  font-weight: 700;
}

.party-summary svg {
  width: 17px;
  height: 17px;
  color: var(--ocean-600);
  flex: none;
}

/* ==========================================================================
   Preset and guide cards
   ========================================================================== */
.st-key-preset_card [data-testid="stVerticalBlock"] {
  gap: 0.62rem;
}

.stApp .st-key-preset_card .stButton > button {
  width: 100%;
  justify-content: flex-start;
  text-align: left;
  border-radius: 13px;
  padding: 0.62rem 0.9rem;
  background: #F7FBFE;
  border: 1px solid rgba(15, 76, 129, 0.12);
  box-shadow: none;
  min-height: 2.55rem;
  color: var(--navy-800);
  transform: none;
}

.stApp .st-key-preset_card .stButton > button:hover {
  background: #FFFFFF;
  border-color: rgba(31, 120, 189, 0.34);
  color: var(--ocean-700);
  transform: translateY(-1px);
  box-shadow: 0 8px 18px rgba(7, 28, 51, 0.06);
}

.stApp .st-key-preset_card .stButton > button p {
  font-weight: 600;
  color: inherit;
}

.preset-description {
  margin: 0.35rem 0 0.1rem 0;
  padding: 0.72rem 0.85rem;
  border-radius: 13px;
  background: rgba(234, 246, 252, 0.7);
  border: 1px solid rgba(31, 120, 189, 0.10);
  font-size: 0.8rem;
  line-height: 1.55;
  color: var(--ink-soft);
}

.preset-description b {
  color: var(--navy-900);
}

.helper-list {
  margin: 0.65rem 0 0 0;
  padding: 0;
  list-style: none;
}

.helper-list li {
  position: relative;
  padding-left: 1.15rem;
  margin-bottom: 0.58rem;
  font-size: 0.81rem;
  line-height: 1.54;
  color: var(--ink-soft);
}

.helper-list li::before {
  content: "";
  position: absolute;
  left: 0;
  top: 0.55rem;
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: var(--aqua-400);
  box-shadow: 0 0 0 3px rgba(92, 200, 215, 0.16);
}

.helper-list li b {
  color: var(--navy-900);
}

.helper-list li:last-child {
  margin-bottom: 0;
}

/* ==========================================================================
   Callouts and badges
   ========================================================================== */
.callout {
  display: flex;
  align-items: flex-start;
  gap: 0.85rem;
  margin: 0.85rem 0;
  padding: 0.95rem 1.05rem;
  border-radius: 16px;
  border: 1px solid rgba(31, 120, 189, 0.14);
  background: linear-gradient(135deg, rgba(234, 246, 252, 0.95), rgba(255, 255, 255, 0.92));
  font-family: var(--font-sans);
}

.callout.brass {
  border-color: rgba(199, 154, 78, 0.3);
  background: linear-gradient(135deg, #FBF5EA, #FFFDF9);
}

.callout-icon {
  width: 34px;
  height: 34px;
  border-radius: 11px;
  display: grid;
  place-items: center;
  flex: none;
  background: rgba(31, 120, 189, 0.10);
  color: var(--ocean-700);
}

.callout.brass .callout-icon {
  background: rgba(199, 154, 78, 0.16);
  color: var(--brass-dark);
}

.callout-icon svg {
  width: 18px;
  height: 18px;
}

.callout-body {
  flex: 1;
  min-width: 0;
}

.callout-body h4 {
  margin: 0.05rem 0 0.22rem 0;
  font-family: var(--font-sans);
  font-size: 0.86rem;
  font-weight: 700;
  color: var(--navy-900);
  letter-spacing: 0.005em;
}

.callout-body p {
  margin: 0;
  font-size: 0.84rem;
  line-height: 1.6;
  color: var(--ink-soft);
}

.badge {
  display: inline-flex;
  align-items: center;
  gap: 0.34rem;
  padding: 0.3rem 0.62rem;
  border-radius: 999px;
  font-family: var(--font-sans);
  font-size: 0.66rem;
  font-weight: 700;
  letter-spacing: 0.07em;
  text-transform: uppercase;
  line-height: 1;
  white-space: nowrap;
}

.badge svg {
  width: 12px;
  height: 12px;
}

.badge-gold {
  background: var(--brass-soft);
  color: var(--brass-dark);
  border: 1px solid rgba(199, 154, 78, 0.3);
}

.badge-soft {
  background: var(--ice-100);
  color: var(--ocean-700);
  border: 1px solid rgba(15, 76, 129, 0.10);
}

/* ==========================================================================
   Prediction results
   ========================================================================== */
.profile-strip {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
  margin: 0.1rem 0 1rem 0;
}

.profile-chip {
  display: inline-flex;
  align-items: baseline;
  gap: 0.4rem;
  padding: 0.48rem 0.78rem;
  border-radius: 12px;
  background: rgba(255, 255, 255, 0.82);
  border: 1px solid var(--line);
  font-size: 0.8rem;
  color: var(--navy-900);
  font-weight: 600;
  white-space: nowrap;
}

.profile-chip small {
  font-size: 0.64rem;
  font-weight: 700;
  letter-spacing: 0.09em;
  text-transform: uppercase;
  color: var(--muted);
}

.result-banner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1.25rem;
  padding: 1.35rem 1.5rem;
  margin: 0.25rem 0 1rem 0;
  border-radius: 22px;
  border: 1px solid rgba(15, 76, 129, 0.12);
  background:
    radial-gradient(340px 180px at 92% 10%, rgba(92, 200, 215, 0.22), transparent 68%),
    linear-gradient(135deg, #FFFFFF 0%, #EDF7FC 100%);
  box-shadow: var(--shadow-card);
}

.result-banner.split {
  border-color: rgba(199, 154, 78, 0.28);
  background:
    radial-gradient(340px 180px at 92% 10%, rgba(224, 186, 114, 0.20), transparent 68%),
    linear-gradient(135deg, #FFFFFF 0%, #FCF6EB 100%);
}

.result-banner-main {
  display: flex;
  align-items: center;
  gap: 1rem;
  min-width: 0;
}

.result-banner-icon {
  width: 48px;
  height: 48px;
  border-radius: 15px;
  display: grid;
  place-items: center;
  flex: none;
  background: linear-gradient(140deg, #0F4C81, #1F78BD);
  color: #FFFFFF;
  box-shadow: 0 10px 22px rgba(15, 76, 129, 0.22);
}

.result-banner.split .result-banner-icon {
  background: linear-gradient(140deg, #B7873F, #DDB66C);
  color: #2A1C06;
  box-shadow: 0 10px 22px rgba(199, 154, 78, 0.24);
}

.result-banner-icon svg {
  width: 24px;
  height: 24px;
}

.result-banner h3 {
  margin: 0.18rem 0 0.25rem 0;
  font-family: var(--font-display);
  font-size: clamp(1.3rem, 2vw, 1.62rem);
  line-height: 1.2;
  font-weight: 700;
  color: var(--navy-900);
  letter-spacing: -0.012em;
}

.result-banner p {
  margin: 0;
  font-size: 0.86rem;
  line-height: 1.58;
  color: var(--ink-soft);
  max-width: 650px;
}

.result-banner-prob {
  flex: none;
  text-align: right;
  padding-left: 1rem;
  border-left: 1px solid rgba(15, 76, 129, 0.10);
}

.result-banner-prob span {
  display: block;
  font-size: 0.63rem;
  font-weight: 700;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: var(--muted);
  margin-bottom: 0.2rem;
}

.result-banner-prob strong {
  display: block;
  font-family: var(--font-display);
  font-size: 2.05rem;
  line-height: 1;
  font-weight: 700;
  color: var(--ocean-700);
  font-variant-numeric: tabular-nums;
}

.result-banner-prob small {
  display: block;
  margin-top: 0.25rem;
  font-size: 0.72rem;
  color: var(--muted);
}

.result-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 0.95rem;
  margin: 0.2rem 0 0.9rem 0;
}

.result-card {
  position: relative;
  padding: 1.35rem 1.35rem 1.25rem 1.35rem;
  border-radius: 22px;
  border: 1px solid var(--line);
  background: rgba(255, 255, 255, 0.9);
  box-shadow: var(--shadow-card);
}

.result-card.recommended {
  border-color: rgba(199, 154, 78, 0.38);
  box-shadow: 0 20px 50px rgba(7, 28, 51, 0.085), inset 0 3px 0 var(--brass);
}

.result-card-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 0.7rem;
  margin-bottom: 1rem;
}

.result-card-head h3 {
  margin: 0;
  font-family: var(--font-display);
  font-size: 1.32rem;
  font-weight: 700;
  line-height: 1.2;
  color: var(--navy-900);
  letter-spacing: -0.012em;
}

.result-card-body {
  display: flex;
  align-items: center;
  gap: 1.25rem;
}

.gauge {
  --p: 50;
  --gauge-color: #1F5D99;
  position: relative;
  width: 132px;
  height: 132px;
  flex: none;
  border-radius: 50%;
  background: conic-gradient(var(--gauge-color) calc(var(--p) * 1%), #E2EEF6 0);
  display: grid;
  place-items: center;
  box-shadow: inset 0 0 0 1px rgba(15, 76, 129, 0.05);
}

.gauge::before {
  content: "";
  position: absolute;
  inset: 10px;
  border-radius: 50%;
  background: #FFFFFF;
  box-shadow: inset 0 2px 8px rgba(7, 28, 51, 0.06);
}

.gauge-inner {
  position: relative;
  z-index: 1;
  text-align: center;
  line-height: 1;
}

.gauge-inner strong {
  display: block;
  font-family: var(--font-display);
  font-size: 1.75rem;
  font-weight: 700;
  color: var(--navy-900);
  letter-spacing: -0.02em;
  font-variant-numeric: tabular-nums;
}

.gauge-inner span {
  display: block;
  margin-top: 0.3rem;
  font-size: 0.53rem;
  font-weight: 700;
  letter-spacing: 0.075em;
  line-height: 1.35;
  text-transform: uppercase;
  color: var(--muted);
}

.verdict-pill {
  display: inline-flex;
  align-items: center;
  gap: 0.42rem;
  padding: 0.4rem 0.72rem;
  border-radius: 999px;
  font-size: 0.75rem;
  font-weight: 700;
  line-height: 1;
  margin-bottom: 0.55rem;
}

.verdict-pill svg {
  width: 14px;
  height: 14px;
}

.verdict-pill.positive {
  background: rgba(31, 120, 189, 0.11);
  color: var(--ocean-700);
}

.verdict-pill.negative {
  background: #E9F0F5;
  color: #3D566B;
}

.result-verdict p {
  margin: 0;
  font-size: 0.84rem;
  line-height: 1.58;
  color: var(--ink-soft);
}

.prob-legend {
  display: flex;
  flex-wrap: wrap;
  gap: 0.4rem 1.15rem;
  margin-top: 1rem;
  padding-top: 0.85rem;
  border-top: 1px solid rgba(15, 76, 129, 0.08);
  font-size: 0.77rem;
  color: var(--muted);
}

.prob-legend span {
  display: inline-flex;
  align-items: center;
  gap: 0.4rem;
}

.prob-legend b {
  color: var(--navy-900);
  font-weight: 700;
  font-variant-numeric: tabular-nums;
}

.legend-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--dot, var(--ocean-500));
  flex: none;
}

/* ==========================================================================
   Setup / error screen and footer
   ========================================================================== */
.setup-wrap {
  max-width: 760px;
  margin: 5rem auto 2rem auto;
  padding: 0 1rem;
}

.setup-card {
  padding: 2.1rem 2.15rem 2rem 2.15rem;
  border-radius: 28px;
  border: 1px solid rgba(255, 255, 255, 0.09);
  background:
    radial-gradient(420px 260px at 92% 0%, rgba(92, 200, 215, 0.25), transparent 65%),
    linear-gradient(135deg, #061A2E 0%, #0A2B4C 55%, #0F4C81 100%);
  color: #D8EDF9;
  box-shadow: 0 30px 70px rgba(7, 28, 51, 0.26);
}

.setup-card .setup-title {
  display: block;
  margin: 0.65rem 0 0.65rem 0;
  font-family: var(--font-display);
  font-size: clamp(2rem, 4vw, 2.7rem);
  line-height: 1.1;
  color: #FFFFFF;
  font-weight: 700;
}

.setup-card p {
  margin: 0 0 0.9rem 0;
  font-size: 0.95rem;
  line-height: 1.68;
  color: #C3DDEE;
}

.setup-card b {
  color: #FFFFFF;
}

.setup-code {
  display: block;
  margin: 0.85rem 0 1.15rem 0;
  padding: 0.9rem 1rem;
  border-radius: 14px;
  background: rgba(3, 15, 28, 0.55);
  border: 1px solid rgba(255, 255, 255, 0.10);
  color: #9AE3EE;
  font-family: "Consolas", "SFMono-Regular", monospace;
  font-size: 0.84rem;
  line-height: 1.7;
  white-space: pre-wrap;
  word-break: break-word;
}

.setup-error {
  margin-top: 0.6rem;
  padding: 0.8rem 0.9rem;
  border-radius: 13px;
  background: rgba(199, 154, 78, 0.13);
  border: 1px solid rgba(224, 186, 114, 0.25);
  color: #F3DDB8;
  font-size: 0.82rem;
  line-height: 1.6;
}

.app-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  flex-wrap: wrap;
  margin-top: 2.8rem;
  padding: 1.35rem 0.2rem 0.4rem 0.2rem;
  border-top: 1px solid rgba(15, 76, 129, 0.10);
  font-family: var(--font-sans);
  font-size: 0.75rem;
  line-height: 1.55;
  color: var(--muted);
}

.footer-brand {
  display: inline-flex;
  align-items: center;
  gap: 0.55rem;
  color: var(--navy-800);
  font-weight: 700;
  letter-spacing: 0.01em;
}

.footer-brand svg {
  width: 22px;
  height: 22px;
}

.footer-note {
  max-width: 650px;
}

/* ==========================================================================
   Responsive adjustments
   ========================================================================== */
@media (max-width: 900px) {
  [data-testid="stMainBlockContainer"],
  .stMainBlockContainer,
  .block-container {
    padding: 3.15rem 1.35rem 1.3rem 1.35rem;
  }

  .result-banner {
    align-items: flex-start;
    flex-wrap: wrap;
  }

  .result-banner-prob {
    text-align: left;
    padding-left: 0;
    border-left: none;
    padding-top: 0.2rem;
  }
}

@media (max-width: 680px) {
  [data-testid="stMainBlockContainer"],
  .stMainBlockContainer,
  .block-container {
    padding: 4rem 0.95rem 1.1rem 0.95rem;
  }

  .st-key-predict_form,
  .st-key-preset_card,
  .st-key-guide_card {
    padding: 1.15rem 1.05rem 1.15rem 1.05rem;
    border-radius: 20px;
  }

  .result-grid {
    grid-template-columns: 1fr;
  }

  .result-card-body {
    flex-direction: column;
    align-items: flex-start;
    gap: 0.9rem;
  }

  .gauge {
    width: 122px;
    height: 122px;
  }

  .result-banner {
    padding: 1.1rem 1.05rem;
    border-radius: 18px;
  }

  .result-banner-main {
    align-items: flex-start;
  }

  .app-footer {
    align-items: flex-start;
    flex-direction: column;
  }
}

@media (prefers-reduced-motion: reduce) {
  html {
    scroll-behavior: auto;
  }

  .stButton > button {
    transition: none !important;
  }
}
"""


def inject_theme() -> None:
    """Inject the global stylesheet once per script run."""

    st.html(f"<style>{_CSS}</style>")


__all__ = ["PALETTE", "inject_theme"]
