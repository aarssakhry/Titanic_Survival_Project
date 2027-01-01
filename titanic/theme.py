"""Ocean-blue visual system for the Streamlit app.

All selectors target stable Streamlit ``data-testid`` attributes or classes
created through ``st.container(key=...)`` (``.st-key-<key>``). Custom content
uses the ``.ts-*`` / component classes emitted by :mod:`titanic.components`.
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
    "ice_200": "#D7ECF8",
    "ice_100": "#EAF6FC",
    "ice_50": "#F5FAFD",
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
  --navy-700: #103759;
  --ocean-700: #0F4C81;
  --ocean-600: #1463A3;
  --ocean-500: #1F78BD;
  --aqua-400: #5CC8D7;
  --aqua-300: #86DCE8;
  --aqua-200: #B9EBF2;
  --ice-200: #D7ECF8;
  --ice-100: #EAF6FC;
  --ice-50: #F5FAFD;
  --paper: #FFFFFF;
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

[data-testid="stAppViewContainer"] {
  background: transparent;
}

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

[data-testid="stHeader"] [data-testid="stToolbar"] {
  color: var(--ink-soft);
}

[data-testid="stToolbar"] {
  right: 0.85rem;
  top: 0.45rem;
}

[data-testid="stDecoration"] {
  display: none;
}

[data-testid="stStatusWidget"] {
  display: none;
}

/* ==========================================================================
   Sidebar navigation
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

[data-testid="stSidebarNav"] {
  padding-top: 0.45rem;
}

[data-testid="stSidebarNav"] > div,
[data-testid="stSidebarNav"] ul {
  gap: 0.22rem;
  padding: 0;
}

[data-testid="stSidebarNav"] li {
  margin: 0;
  padding: 0;
}

[data-testid="stSidebarNav"] a {
  display: flex;
  align-items: center;
  gap: 0.7rem;
  margin: 0.12rem 0.45rem;
  padding: 0.68rem 0.85rem;
  border-radius: 13px;
  color: #BBD9EC !important;
  text-decoration: none !important;
  font-family: var(--font-sans);
  font-size: 0.94rem;
  font-weight: 500;
  letter-spacing: 0.005em;
  transition: background 180ms ease, color 180ms ease, box-shadow 180ms ease;
}

[data-testid="stSidebarNav"] a span {
  color: inherit;
}

[data-testid="stSidebarNav"] a p {
  color: inherit !important;
  font-family: var(--font-sans);
}

[data-testid="stSidebarNav"] a:hover {
  background: rgba(255, 255, 255, 0.075);
  color: #FFFFFF !important;
}

[data-testid="stSidebarNav"] a:focus-visible {
  outline: 2px solid var(--aqua-400);
  outline-offset: 2px;
}

[data-testid="stSidebarNav"] a[aria-current="page"] {
  background: linear-gradient(100deg, rgba(92, 200, 215, 0.25) 0%, rgba(92, 200, 215, 0.06) 100%);
  color: #FFFFFF !important;
  font-weight: 600;
  box-shadow: inset 3px 0 0 var(--aqua-400), 0 10px 24px rgba(0, 0, 0, 0.14);
}

[data-testid="stSidebarNav"] a[aria-current="page"] [data-testid="stIconMaterial"] {
  color: var(--aqua-300) !important;
}

[data-testid="stSidebarNavSeparator"] {
  display: none;
}

[data-testid="stSidebarCollapseButton"] button,
[data-testid="stSidebarCollapsedControl"] button {
  color: #DCEEF9;
}

[data-testid="stSidebarCollapsedControl"] {
  color: var(--ocean-700);
}

/* Sidebar status card (rendered through st.html inside st.sidebar) */
.side-status {
  margin: 1.55rem 0.55rem 0;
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

.eyebrow.brass {
  color: var(--brass-dark);
}

.eyebrow.brass::before {
  background: linear-gradient(90deg, var(--brass), #E4C384);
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

/* ==========================================================================
   Hero (Overview)
   ========================================================================== */
.st-key-hero {
  position: relative;
  overflow: hidden;
  margin: 0 0 1.05rem 0;
  padding: 2.5rem 2.6rem 2.3rem 2.6rem;
  border-radius: 30px;
  border: 1px solid rgba(255, 255, 255, 0.09);
  background:
    radial-gradient(560px 320px at 88% 12%, rgba(92, 200, 215, 0.27), transparent 64%),
    radial-gradient(420px 300px at 4% 100%, rgba(31, 120, 189, 0.35), transparent 70%),
    linear-gradient(125deg, #051729 0%, #082340 44%, #0D3E69 100%);
  box-shadow: 0 30px 72px rgba(7, 28, 51, 0.24);
}

.st-key-hero::before {
  content: "";
  position: absolute;
  inset: 0;
  pointer-events: none;
  background-image: radial-gradient(rgba(255, 255, 255, 0.2) 1px, transparent 1.2px);
  background-size: 28px 28px;
  opacity: 0.22;
  -webkit-mask-image: linear-gradient(100deg, rgba(0, 0, 0, 0.55), transparent 52%);
  mask-image: linear-gradient(100deg, rgba(0, 0, 0, 0.55), transparent 52%);
}

.st-key-hero > div {
  position: relative;
  z-index: 1;
}

.hero-copy {
  padding-right: 0.4rem;
}

.hero-badge {
  display: inline-flex;
  align-items: center;
  gap: 0.58rem;
  padding: 0.42rem 0.82rem;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.075);
  border: 1px solid rgba(255, 255, 255, 0.14);
  color: #C5E9F6;
  font-family: var(--font-sans);
  font-size: 0.66rem;
  font-weight: 700;
  letter-spacing: 0.145em;
  text-transform: uppercase;
  line-height: 1;
}

.hero-badge-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: var(--aqua-300);
  box-shadow: 0 0 0 4px rgba(134, 220, 232, 0.14);
}

.hero-title {
  margin: 1.08rem 0 1rem 0;
  padding: 0;
  font-family: var(--font-display);
  font-weight: 700;
  font-size: clamp(2.5rem, 4.15vw, 3.95rem);
  line-height: 1.035;
  letter-spacing: -0.022em;
  color: #F7FCFF;
}

.hero-title em {
  font-style: italic;
  color: #7DD9E6;
}

.hero-lead {
  margin: 0 0 1.35rem 0;
  max-width: 560px;
  font-family: var(--font-sans);
  font-size: 1.02rem;
  line-height: 1.68;
  color: #C3DDEE;
}

.hero-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 0.45rem 1.25rem;
  margin-top: 1.15rem;
  color: #A3C8DF;
  font-family: var(--font-sans);
  font-size: 0.77rem;
  letter-spacing: 0.015em;
}

.hero-meta span {
  display: inline-flex;
  align-items: center;
  gap: 0.42rem;
}

.hero-meta svg {
  width: 14px;
  height: 14px;
  color: var(--aqua-300);
  flex: none;
}

.hero-art {
  display: flex;
  align-items: center;
  justify-content: center;
  min-width: 0;
}

.hero-art svg {
  display: block;
  width: 100%;
  max-width: 525px;
  height: auto;
}

.hero-art .wave-drift-a {
  animation: heroDrift 11s ease-in-out infinite alternate;
}

.hero-art .wave-drift-b {
  animation: heroDrift 8.5s ease-in-out infinite alternate-reverse;
}

@keyframes heroDrift {
  from { transform: translateX(-9px); }
  to { transform: translateX(9px); }
}

/* Hero buttons (native Streamlit buttons inside the keyed hero container) */
.st-key-hero .stButton > button {
  min-height: 2.9rem;
  padding: 0.68rem 1.3rem;
  border-radius: 999px;
  font-weight: 700;
  font-size: 0.9rem;
  letter-spacing: 0.005em;
  transition: transform 170ms ease, box-shadow 170ms ease, background 170ms ease;
}

/* ==========================================================================
   HTML components: stats, feature cards, callouts, tables, badges
   ========================================================================== */
.stat-grid {
  display: grid;
  gap: 0.95rem;
  margin: 0.95rem 0 1.2rem 0;
}

.stat-grid.cols-2 { grid-template-columns: repeat(2, minmax(0, 1fr)); }
.stat-grid.cols-3 { grid-template-columns: repeat(3, minmax(0, 1fr)); }
.stat-grid.cols-4 { grid-template-columns: repeat(4, minmax(0, 1fr)); }
.stat-grid.tight { margin: 0.8rem 0 0.4rem 0; }

.stat-card {
  position: relative;
  overflow: hidden;
  padding: 1.18rem 1.22rem 1.12rem 1.22rem;
  border-radius: 20px;
  border: 1px solid var(--line);
  background: rgba(255, 255, 255, 0.88);
  box-shadow: var(--shadow-soft);
  backdrop-filter: blur(8px);
}

.stat-card::after {
  content: "";
  position: absolute;
  top: -28px;
  right: -28px;
  width: 92px;
  height: 92px;
  border-radius: 50%;
  background: radial-gradient(circle, rgba(92, 200, 215, 0.18), transparent 68%);
  pointer-events: none;
}

.stat-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.75rem;
  margin-bottom: 0.52rem;
}

.stat-label {
  font-size: 0.66rem;
  font-weight: 700;
  letter-spacing: 0.13em;
  text-transform: uppercase;
  color: var(--muted);
  line-height: 1.35;
}

.stat-icon {
  width: 34px;
  height: 34px;
  border-radius: 11px;
  display: grid;
  place-items: center;
  flex: none;
  background: var(--ice-100);
  color: var(--ocean-700);
}

.stat-icon svg { width: 18px; height: 18px; }
.stat-icon.aqua { background: rgba(92, 200, 215, 0.16); color: #15758A; }
.stat-icon.brass { background: var(--brass-soft); color: var(--brass-dark); }

.stat-value {
  font-family: var(--font-display);
  font-size: clamp(1.65rem, 2.25vw, 2.12rem);
  font-weight: 700;
  line-height: 1.1;
  letter-spacing: -0.012em;
  color: var(--navy-900);
  font-variant-numeric: tabular-nums;
}

.stat-helper {
  margin-top: 0.32rem;
  font-size: 0.79rem;
  line-height: 1.48;
  color: var(--muted);
}

.card-grid {
  display: grid;
  gap: 0.95rem;
  margin: 0.95rem 0 1.2rem 0;
}

.card-grid.cols-2 { grid-template-columns: repeat(2, minmax(0, 1fr)); }
.card-grid.cols-3 { grid-template-columns: repeat(3, minmax(0, 1fr)); }
.card-grid.cols-4 { grid-template-columns: repeat(4, minmax(0, 1fr)); }

.feature-card {
  position: relative;
  padding: 1.4rem 1.35rem 1.3rem 1.35rem;
  border-radius: 22px;
  border: 1px solid var(--line);
  background: rgba(255, 255, 255, 0.86);
  box-shadow: var(--shadow-soft);
  transition: transform 190ms ease, box-shadow 190ms ease;
}

.feature-card:hover {
  transform: translateY(-3px);
  box-shadow: 0 22px 46px rgba(7, 28, 51, 0.09);
}

.feature-card.compact {
  padding: 1.15rem 1.2rem 1.1rem 1.2rem;
  border-radius: 19px;
}

.icon-badge {
  width: 44px;
  height: 44px;
  border-radius: 14px;
  display: grid;
  place-items: center;
  margin-bottom: 0.95rem;
  background: linear-gradient(140deg, #0F4C81, #1F78BD);
  color: #FFFFFF;
  box-shadow: 0 9px 20px rgba(15, 76, 129, 0.22);
  flex: none;
}

.icon-badge.aqua {
  background: linear-gradient(140deg, #2E9DB0, #72D6E2);
  color: #042237;
  box-shadow: 0 9px 20px rgba(58, 167, 184, 0.22);
}

.icon-badge.brass {
  background: linear-gradient(140deg, #B7873F, #E0BA72);
  color: #2A1C06;
  box-shadow: 0 9px 20px rgba(199, 154, 78, 0.24);
}

.icon-badge.soft {
  background: var(--ice-100);
  color: var(--ocean-700);
  box-shadow: none;
}

.icon-badge.small {
  width: 36px;
  height: 36px;
  border-radius: 11px;
  margin-bottom: 0;
}

.icon-badge svg { width: 22px; height: 22px; }
.icon-badge.small svg { width: 18px; height: 18px; }

.mini-kicker {
  font-size: 0.64rem;
  font-weight: 700;
  letter-spacing: 0.145em;
  text-transform: uppercase;
  color: var(--ocean-600);
  margin-bottom: 0.34rem;
}

.mini-kicker.brass { color: var(--brass-dark); }
.mini-kicker.aqua { color: #15758A; }

.feature-card h3 {
  margin: 0 0 0.45rem 0;
  font-family: var(--font-display);
  font-size: 1.28rem;
  font-weight: 700;
  line-height: 1.22;
  letter-spacing: -0.012em;
  color: var(--navy-900);
}

.feature-card.compact h3 { font-size: 1.12rem; }

.feature-card p {
  margin: 0;
  font-size: 0.9rem;
  line-height: 1.64;
  color: var(--ink-soft);
}

.feature-card.compact p { font-size: 0.84rem; line-height: 1.58; }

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

.callout.navy {
  border-color: rgba(255, 255, 255, 0.08);
  background: linear-gradient(135deg, #071C33, #0E3B64);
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

.callout.brass .callout-icon { background: rgba(199, 154, 78, 0.16); color: var(--brass-dark); }
.callout.navy .callout-icon { background: rgba(92, 200, 215, 0.16); color: var(--aqua-300); }
.callout-icon svg { width: 18px; height: 18px; }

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

.callout.navy .callout-body h4 { color: #FFFFFF; }
.callout.navy .callout-body p { color: #C5E0F0; }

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

.badge svg { width: 12px; height: 12px; }
.badge-gold { background: var(--brass-soft); color: var(--brass-dark); border: 1px solid rgba(199, 154, 78, 0.3); }
.badge-soft { background: var(--ice-100); color: var(--ocean-700); border: 1px solid rgba(15, 76, 129, 0.10); }
.badge-aqua { background: rgba(92, 200, 215, 0.16); color: #0E6679; border: 1px solid rgba(46, 157, 176, 0.18); }
.badge-dark { background: rgba(255, 255, 255, 0.1); color: #DDF2FB; border: 1px solid rgba(255, 255, 255, 0.16); }

.table-wrap {
  margin: 0.7rem 0 0.9rem 0;
  border-radius: 18px;
  border: 1px solid var(--line);
  background: rgba(255, 255, 255, 0.9);
  overflow-x: auto;
  box-shadow: var(--shadow-soft);
}

table.data-table {
  width: 100%;
  border-collapse: collapse;
  font-family: var(--font-sans);
  font-size: 0.86rem;
}

table.data-table th {
  padding: 0.82rem 1rem;
  text-align: left;
  background: rgba(230, 242, 250, 0.72);
  color: var(--navy-800);
  font-size: 0.65rem;
  font-weight: 700;
  letter-spacing: 0.115em;
  text-transform: uppercase;
  white-space: nowrap;
}

table.data-table td {
  padding: 0.8rem 1rem;
  border-top: 1px solid rgba(15, 76, 129, 0.075);
  color: var(--ink-soft);
  font-variant-numeric: tabular-nums;
  vertical-align: middle;
}

table.data-table td.model-name {
  color: var(--navy-900);
  font-weight: 700;
  white-space: nowrap;
}

table.data-table td.num { font-weight: 600; color: var(--navy-800); }
table.data-table td b { color: var(--navy-900); font-weight: 700; }
table.data-table td .num-strong { color: var(--navy-900); font-weight: 700; }
table.data-table td .num-muted { color: var(--muted); font-size: 0.78rem; white-space: nowrap; }
table.data-table tr.highlight td { background: rgba(234, 246, 252, 0.5); }
table.data-table tr.highlight td:first-child { box-shadow: inset 3px 0 0 var(--brass); }

/* ==========================================================================
   Keyed container cards
   ========================================================================== */
.st-key-predict_form,
.st-key-preset_card,
.st-key-guide_card,
.st-key-batch_upload_card,
.st-key-batch_results_card,
.st-key-home_steps_card,
.st-key-snapshot_card,
.st-key-chart_metrics,
.st-key-chart_roc,
.st-key-chart_cm_lr,
.st-key-chart_cm_rf,
.st-key-chart_drivers_rf,
.st-key-chart_drivers_lr,
.st-key-chart_data_sex,
.st-key-chart_data_class,
.st-key-about_features {
  border-radius: var(--radius-card);
  border: 1px solid var(--line);
  background: rgba(255, 255, 255, 0.88);
  box-shadow: var(--shadow-soft);
  padding: 1.35rem 1.4rem 1.35rem 1.4rem;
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

.st-key-chart_metrics,
.st-key-chart_roc,
.st-key-chart_cm_lr,
.st-key-chart_cm_rf,
.st-key-chart_drivers_rf,
.st-key-chart_drivers_lr,
.st-key-chart_data_sex,
.st-key-chart_data_class {
  padding: 1.2rem 1.25rem 1.1rem 1.25rem;
}

.st-key-snapshot_card {
  position: relative;
  overflow: hidden;
  border: 1px solid rgba(255, 255, 255, 0.09);
  background:
    radial-gradient(300px 200px at 100% 0%, rgba(92, 200, 215, 0.25), transparent 68%),
    linear-gradient(140deg, #071C33 0%, #0C3358 55%, #0F4C81 100%);
  box-shadow: 0 22px 52px rgba(7, 28, 51, 0.20);
  padding: 1.7rem 1.65rem 1.55rem 1.65rem;
  min-height: 100%;
}

.st-key-snapshot_card::after {
  content: "";
  position: absolute;
  right: -46px;
  bottom: -54px;
  width: 190px;
  height: 190px;
  border-radius: 50%;
  border: 1px solid rgba(255, 255, 255, 0.08);
  box-shadow: 0 0 0 24px rgba(255, 255, 255, 0.025), 0 0 0 52px rgba(255, 255, 255, 0.02);
  pointer-events: none;
}

.st-key-snapshot_card > div { position: relative; z-index: 1; }

.snapshot-eyebrow {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  font-size: 0.65rem;
  font-weight: 700;
  letter-spacing: 0.15em;
  text-transform: uppercase;
  color: var(--aqua-300);
}

.snapshot-model {
  margin: 0.55rem 0 0.35rem 0;
  font-family: var(--font-display);
  font-size: clamp(1.85rem, 2.6vw, 2.35rem);
  line-height: 1.12;
  font-weight: 700;
  color: #FFFFFF;
  letter-spacing: -0.015em;
}

.snapshot-copy {
  margin: 0 0 1.1rem 0;
  max-width: 420px;
  color: #C2DEEF;
  font-size: 0.88rem;
  line-height: 1.62;
}

.snapshot-stats {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 0.65rem;
  margin: 0.2rem 0 1.15rem 0;
}

.snapshot-stat {
  padding: 0.72rem 0.75rem;
  border-radius: 14px;
  background: rgba(255, 255, 255, 0.07);
  border: 1px solid rgba(255, 255, 255, 0.09);
}

.snapshot-stat span {
  display: block;
  font-size: 0.62rem;
  font-weight: 700;
  letter-spacing: 0.11em;
  text-transform: uppercase;
  color: #9FC6DF;
  margin-bottom: 0.25rem;
}

.snapshot-stat b {
  display: block;
  font-family: var(--font-display);
  font-size: 1.32rem;
  font-weight: 700;
  color: #FFFFFF;
  line-height: 1.15;
  font-variant-numeric: tabular-nums;
}

/* ==========================================================================
   Native Streamlit widgets
   ========================================================================== */
[data-testid="stWidgetLabel"] p {
  font-family: var(--font-sans);
  font-size: 0.8rem;
  font-weight: 600;
  letter-spacing: 0.012em;
  color: var(--navy-800);
}

[data-testid="stWidgetLabel"] label p {
  color: var(--navy-800);
}

/* Buttons */
.stButton > button,
.stDownloadButton > button,
[data-testid="stFormSubmitButton"] > button {
  min-height: 2.72rem;
  padding: 0.58rem 1.18rem;
  border-radius: 999px;
  font-family: var(--font-sans);
  font-size: 0.88rem;
  font-weight: 600;
  letter-spacing: 0.005em;
  transition: transform 160ms ease, box-shadow 160ms ease, background 160ms ease, border-color 160ms ease;
}

.stButton > button:focus-visible,
.stDownloadButton > button:focus-visible {
  outline: 2px solid var(--aqua-400);
  outline-offset: 2px;
}

.stButton > button[kind="primary"],
.stButton > button[data-testid="stBaseButton-primary"],
.stDownloadButton > button[kind="primary"],
.stDownloadButton > button[data-testid="stBaseButton-primary"] {
  background: linear-gradient(135deg, #0F4C81 0%, #1C70B4 100%);
  color: #FFFFFF;
  border: 1px solid rgba(255, 255, 255, 0.14);
  box-shadow: 0 11px 24px rgba(15, 76, 129, 0.24);
}

.stButton > button[kind="primary"]:hover,
.stButton > button[data-testid="stBaseButton-primary"]:hover,
.stDownloadButton > button[kind="primary"]:hover,
.stDownloadButton > button[data-testid="stBaseButton-primary"]:hover {
  background: linear-gradient(135deg, #0D4474 0%, #1A68A8 100%);
  color: #FFFFFF;
  transform: translateY(-1px);
  box-shadow: 0 15px 28px rgba(15, 76, 129, 0.28);
}

.stButton > button[kind="secondary"],
.stButton > button[data-testid="stBaseButton-secondary"],
.stDownloadButton > button[kind="secondary"],
.stDownloadButton > button[data-testid="stBaseButton-secondary"] {
  background: rgba(255, 255, 255, 0.85);
  color: var(--navy-800);
  border: 1px solid rgba(15, 76, 129, 0.17);
  box-shadow: 0 6px 16px rgba(7, 28, 51, 0.04);
}

.stButton > button[kind="secondary"]:hover,
.stButton > button[data-testid="stBaseButton-secondary"]:hover,
.stDownloadButton > button[kind="secondary"]:hover,
.stDownloadButton > button[data-testid="stBaseButton-secondary"]:hover {
  background: #FFFFFF;
  color: var(--ocean-700);
  border-color: rgba(31, 120, 189, 0.36);
  transform: translateY(-1px);
  box-shadow: 0 9px 20px rgba(7, 28, 51, 0.08);
}

/* Text / number / select inputs */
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

/* Segmented controls */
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

/* Tabs (Streamlit 1.69 uses react-aria tablist / stTab elements) */
[data-testid="stTabs"] [role="tablist"] {
  display: inline-flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.3rem;
  width: auto;
  max-width: 100%;
  padding: 0.32rem;
  border-radius: 999px;
  border: 1px solid var(--line) !important;
  border-bottom: 1px solid var(--line) !important;
  background: rgba(255, 255, 255, 0.8);
  box-shadow: 0 8px 20px rgba(7, 28, 51, 0.04);
  margin-bottom: 1.2rem;
}

[data-testid="stTabs"] [data-testid="stTab"] {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  height: auto;
  min-height: 2.3rem;
  padding: 0.42rem 1.05rem;
  border: none !important;
  border-radius: 999px;
  background: transparent;
  color: var(--ink-soft);
  font-family: var(--font-sans);
  font-size: 0.85rem;
  font-weight: 600;
  cursor: pointer;
  transition: background 160ms ease, color 160ms ease, box-shadow 160ms ease;
}

[data-testid="stTabs"] [data-testid="stTab"] p {
  color: inherit !important;
  font-family: var(--font-sans);
  font-size: 0.85rem;
  font-weight: 600;
}

[data-testid="stTabs"] [data-testid="stTab"]:hover {
  background: rgba(234, 246, 252, 0.9);
  color: var(--ocean-700);
}

[data-testid="stTabs"] [data-testid="stTab"][data-selected="true"],
[data-testid="stTabs"] [data-testid="stTab"][aria-selected="true"] {
  background: linear-gradient(135deg, #0F4C81, #1B6DB0);
  color: #FFFFFF !important;
  box-shadow: 0 8px 18px rgba(15, 76, 129, 0.22);
}

[data-testid="stTabs"] [data-testid="stTab"][data-selected="true"] p,
[data-testid="stTabs"] [data-testid="stTab"][aria-selected="true"] p {
  color: #FFFFFF !important;
}

[data-testid="stTabs"] .react-aria-SelectionIndicator,
[data-testid="stTabs"] [data-baseweb="tab-highlight"],
[data-testid="stTabs"] [data-baseweb="tab-border"] {
  display: none !important;
}

[data-testid="stTabs"] [role="tabpanel"] {
  padding-top: 0.1rem;
}

/* File uploader */
[data-testid="stFileUploaderDropzone"] {
  padding: 1.25rem 1rem;
  border-radius: 18px;
  border: 1.5px dashed rgba(15, 76, 129, 0.28);
  background: linear-gradient(135deg, rgba(234, 246, 252, 0.82), rgba(255, 255, 255, 0.92));
  transition: border-color 160ms ease, background 160ms ease;
}

[data-testid="stFileUploaderDropzone"]:hover {
  border-color: var(--ocean-500);
  background: #F2FAFE;
}

[data-testid="stFileUploaderDropzoneInstructions"] span {
  color: var(--ink-soft);
}

[data-testid="stFileUploaderDropzoneInstructions"] small {
  color: var(--muted);
}

/* Dataframes */
[data-testid="stDataFrame"] {
  border-radius: 14px;
  overflow: hidden;
  border: 1px solid rgba(15, 76, 129, 0.10);
}

/* Expanders */
[data-testid="stExpander"] details {
  border-radius: 16px;
  border: 1px solid var(--line);
  background: rgba(255, 255, 255, 0.75);
}

[data-testid="stExpander"] summary p {
  font-weight: 600;
  color: var(--navy-800);
}

/* Alerts */
[data-testid="stAlert"] {
  border-radius: 15px;
}

/* ==========================================================================
   Predict page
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

.party-summary b { color: var(--navy-900); font-weight: 700; }
.party-summary svg { width: 17px; height: 17px; color: var(--ocean-600); flex: none; }

.preset-btn-label {
  display: flex;
  align-items: center;
  gap: 0.65rem;
}

.preset-description {
  margin: 0.55rem 0 0.1rem 0;
  padding: 0.72rem 0.85rem;
  border-radius: 13px;
  background: rgba(234, 246, 252, 0.7);
  border: 1px solid rgba(31, 120, 189, 0.10);
  font-size: 0.8rem;
  line-height: 1.55;
  color: var(--ink-soft);
}

.preset-description b { color: var(--navy-900); }

.st-key-preset_card [data-testid="stVerticalBlock"] {
  gap: 0.62rem;
}

.st-key-preset_card .stButton > button {
  width: 100%;
  justify-content: flex-start;
  text-align: left;
  border-radius: 13px;
  padding: 0.62rem 0.9rem;
  background: #F7FBFE;
  border: 1px solid rgba(15, 76, 129, 0.12);
  box-shadow: none;
  min-height: 2.55rem;
}

.st-key-preset_card .stButton > button:hover {
  background: #FFFFFF;
  border-color: rgba(31, 120, 189, 0.34);
  color: var(--ocean-700);
  transform: translateY(-1px);
  box-shadow: 0 8px 18px rgba(7, 28, 51, 0.06);
}

.st-key-preset_card .stButton > button p {
  font-weight: 600;
}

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

.result-banner-icon svg { width: 24px; height: 24px; }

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

.verdict-pill svg { width: 14px; height: 14px; }
.verdict-pill.positive { background: rgba(31, 120, 189, 0.11); color: var(--ocean-700); }
.verdict-pill.negative { background: #E9F0F5; color: #3D566B; }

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

.prob-legend b { color: var(--navy-900); font-weight: 700; font-variant-numeric: tabular-nums; }

.legend-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--dot, var(--ocean-500));
  flex: none;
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

.helper-list li b { color: var(--navy-900); }
.helper-list li:last-child { margin-bottom: 0; }

/* ==========================================================================
   Overview page specifics
   ========================================================================== */
.steps {
  margin-top: 0.25rem;
}

.step {
  display: flex;
  align-items: flex-start;
  gap: 1rem;
  padding: 0.95rem 0;
  border-top: 1px solid rgba(15, 76, 129, 0.08);
}

.step:first-child { border-top: none; padding-top: 0.35rem; }
.step:last-child { padding-bottom: 0.2rem; }

.step-num {
  flex: none;
  width: 42px;
  height: 42px;
  border-radius: 13px;
  display: grid;
  place-items: center;
  background: var(--ice-100);
  border: 1px solid rgba(31, 120, 189, 0.10);
  color: var(--ocean-700);
  font-family: var(--font-display);
  font-size: 0.95rem;
  font-weight: 700;
}

.step h4 {
  margin: 0.15rem 0 0.28rem 0;
  font-family: var(--font-sans);
  font-size: 0.92rem;
  font-weight: 700;
  color: var(--navy-900);
}

.step p {
  margin: 0;
  font-size: 0.85rem;
  line-height: 1.62;
  color: var(--ink-soft);
}

/* ==========================================================================
   Insights page
   ========================================================================== */
.insight-hero {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1.25rem;
  margin: 0.25rem 0 1.25rem 0;
  padding: 1.3rem 1.45rem;
  border-radius: 22px;
  border: 1px solid rgba(199, 154, 78, 0.30);
  background:
    radial-gradient(360px 180px at 94% 6%, rgba(224, 186, 114, 0.24), transparent 68%),
    linear-gradient(135deg, #FFFFFF 0%, #FBF5EA 100%);
  box-shadow: var(--shadow-card);
}

.insight-hero-main {
  display: flex;
  align-items: center;
  gap: 1rem;
  min-width: 0;
}

.insight-hero-icon {
  width: 48px;
  height: 48px;
  border-radius: 15px;
  display: grid;
  place-items: center;
  flex: none;
  background: linear-gradient(140deg, #B7873F, #E0BA72);
  color: #2A1C06;
  box-shadow: 0 10px 22px rgba(199, 154, 78, 0.24);
}

.insight-hero-icon svg { width: 24px; height: 24px; }

.insight-hero h3 {
  margin: 0.18rem 0 0.22rem 0;
  font-family: var(--font-display);
  font-size: 1.5rem;
  font-weight: 700;
  color: var(--navy-900);
  line-height: 1.2;
}

.insight-hero p {
  margin: 0;
  font-size: 0.86rem;
  line-height: 1.58;
  color: var(--ink-soft);
  max-width: 700px;
}

.insight-hero-metric {
  flex: none;
  text-align: right;
  padding-left: 1.15rem;
  border-left: 1px solid rgba(199, 154, 78, 0.25);
}

.insight-hero-metric span {
  display: block;
  font-size: 0.62rem;
  font-weight: 700;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: var(--brass-dark);
  margin-bottom: 0.2rem;
}

.insight-hero-metric strong {
  display: block;
  font-family: var(--font-display);
  font-size: 2rem;
  line-height: 1;
  font-weight: 700;
  color: var(--navy-900);
  font-variant-numeric: tabular-nums;
}

.insight-hero-metric small {
  display: block;
  margin-top: 0.25rem;
  font-size: 0.72rem;
  color: var(--muted);
}

.chart-title {
  margin: 0.05rem 0 0.15rem 0;
  font-family: var(--font-display);
  font-size: 1.12rem;
  font-weight: 700;
  color: var(--navy-900);
  letter-spacing: -0.008em;
}

.chart-sub {
  margin: 0 0 0.45rem 0;
  font-size: 0.79rem;
  line-height: 1.52;
  color: var(--muted);
}

.model-note {
  margin-top: 0.65rem;
  padding-top: 0.7rem;
  border-top: 1px solid rgba(15, 76, 129, 0.08);
  font-size: 0.78rem;
  line-height: 1.6;
  color: var(--muted);
}

.model-note b { color: var(--navy-800); font-weight: 600; }

.param-grid {
  display: flex;
  flex-wrap: wrap;
  gap: 0.65rem;
  margin-top: 0.95rem;
}

.param-chip {
  flex: 1 1 128px;
  padding: 0.72rem 0.8rem;
  border-radius: 14px;
  background: rgba(234, 246, 252, 0.7);
  border: 1px solid rgba(31, 120, 189, 0.10);
}

.param-chip span {
  display: block;
  font-size: 0.62rem;
  font-weight: 700;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  color: var(--muted);
  margin-bottom: 0.24rem;
}

.param-chip b {
  display: block;
  font-size: 0.88rem;
  font-weight: 600;
  color: var(--navy-900);
  line-height: 1.35;
  word-break: break-word;
}

.about-feature-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 0.8rem;
  margin-top: 0.85rem;
}

.about-feature {
  padding: 0.95rem 1rem 0.95rem 1rem;
  border-radius: 16px;
  border: 1px solid var(--line);
  background: rgba(247, 251, 254, 0.85);
}

.about-feature-top {
  display: flex;
  align-items: center;
  gap: 0.55rem;
  margin-bottom: 0.38rem;
}

.about-feature-top span.code {
  display: inline-flex;
  align-items: center;
  padding: 0.2rem 0.46rem;
  border-radius: 6px;
  background: var(--navy-900);
  color: #DDF2FB;
  font-family: "Consolas", "SFMono-Regular", monospace;
  font-size: 0.66rem;
  letter-spacing: 0.02em;
}

.about-feature h4 {
  margin: 0;
  font-family: var(--font-sans);
  font-size: 0.86rem;
  font-weight: 700;
  color: var(--navy-900);
}

.about-feature p {
  margin: 0;
  font-size: 0.8rem;
  line-height: 1.58;
  color: var(--ink-soft);
}

/* ==========================================================================
   Batch page
   ========================================================================== */
.batch-steps {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 0.7rem;
  margin: 0.25rem 0 1.05rem 0;
}

.batch-step {
  display: flex;
  align-items: flex-start;
  gap: 0.65rem;
  padding: 0.72rem 0.8rem;
  border-radius: 14px;
  background: rgba(234, 246, 252, 0.65);
  border: 1px solid rgba(31, 120, 189, 0.09);
}

.batch-step-num {
  width: 26px;
  height: 26px;
  border-radius: 9px;
  display: grid;
  place-items: center;
  flex: none;
  background: #FFFFFF;
  color: var(--ocean-700);
  font-size: 0.72rem;
  font-weight: 700;
  border: 1px solid rgba(15, 76, 129, 0.10);
}

.batch-step b {
  display: block;
  font-size: 0.79rem;
  font-weight: 700;
  color: var(--navy-900);
  line-height: 1.35;
}

.batch-step span {
  display: block;
  margin-top: 0.12rem;
  font-size: 0.72rem;
  line-height: 1.45;
  color: var(--muted);
}

.upload-actions {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  flex-wrap: wrap;
  margin-top: 0.2rem;
}

.required-cols {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.38rem;
  margin-top: 0.5rem;
  font-size: 0.75rem;
  color: var(--muted);
}

.required-cols code {
  padding: 0.18rem 0.42rem;
  border-radius: 6px;
  background: var(--ice-100);
  color: var(--ocean-700);
  font-family: "Consolas", "SFMono-Regular", monospace;
  font-size: 0.7rem;
}

.batch-result-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 1rem;
  flex-wrap: wrap;
  margin-bottom: 0.25rem;
}

.batch-result-head h3 {
  margin: 0.3rem 0 0.28rem 0;
  font-family: var(--font-display);
  font-size: 1.45rem;
  font-weight: 700;
  color: var(--navy-900);
  letter-spacing: -0.012em;
}

.batch-result-head p {
  margin: 0;
  font-size: 0.85rem;
  line-height: 1.58;
  color: var(--ink-soft);
}

/* ==========================================================================
   Setup / error screen, empty states, footer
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

.empty-state {
  padding: 1.7rem 1.4rem;
  border-radius: 20px;
  border: 1.5px dashed rgba(15, 76, 129, 0.20);
  background: rgba(255, 255, 255, 0.55);
  text-align: center;
  color: var(--ink-soft);
}

.empty-state .icon-badge {
  margin: 0 auto 0.8rem auto;
}

.empty-state h3 {
  margin: 0 0 0.3rem 0;
  font-family: var(--font-display);
  font-size: 1.25rem;
  font-weight: 700;
  color: var(--navy-900);
}

.empty-state p {
  margin: 0 auto;
  max-width: 480px;
  font-size: 0.85rem;
  line-height: 1.6;
  color: var(--muted);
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

.footer-brand svg { width: 22px; height: 22px; }
.footer-note { max-width: 650px; }

/* ==========================================================================
   Responsive adjustments
   ========================================================================== */
@media (max-width: 1100px) {
  .stat-grid.cols-4 { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .card-grid.cols-3 { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .param-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}

@media (max-width: 900px) {
  [data-testid="stMainBlockContainer"],
  .stMainBlockContainer,
  .block-container {
    padding: 3.15rem 1.35rem 1.3rem 1.35rem;
  }

  .st-key-hero {
    padding: 1.9rem 1.6rem 1.6rem 1.6rem;
    border-radius: 26px;
  }

  .hero-art svg { max-width: 420px; }

  .card-grid.cols-3,
  .card-grid.cols-4,
  .about-feature-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .result-banner { align-items: flex-start; flex-wrap: wrap; }
  .result-banner-prob { text-align: left; padding-left: 0; border-left: none; padding-top: 0.2rem; }
  .insight-hero { align-items: flex-start; flex-wrap: wrap; }
  .insight-hero-metric { text-align: left; padding-left: 0; border-left: none; }
}

@media (max-width: 680px) {
  [data-testid="stMainBlockContainer"],
  .stMainBlockContainer,
  .block-container {
    padding: 4rem 0.95rem 1.1rem 0.95rem;
  }

  .st-key-hero {
    padding: 1.55rem 1.2rem 1.3rem 1.2rem;
    border-radius: 22px;
  }

  .hero-art { display: none; }
  .hero-title { font-size: 2.35rem; }
  .hero-lead { font-size: 0.95rem; }

  .stat-grid.cols-2,
  .stat-grid.cols-3,
  .stat-grid.cols-4,
  .card-grid.cols-2,
  .card-grid.cols-3,
  .card-grid.cols-4,
  .about-feature-grid,
  .result-grid {
    grid-template-columns: 1fr;
  }

  .stat-grid.cols-4 { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .stat-card { padding: 1rem 1rem 0.95rem 1rem; border-radius: 17px; }
  .stat-value { font-size: 1.55rem; }
  .stat-helper { font-size: 0.74rem; }

  .st-key-predict_form,
  .st-key-preset_card,
  .st-key-guide_card,
  .st-key-batch_upload_card,
  .st-key-batch_results_card,
  .st-key-home_steps_card,
  .st-key-snapshot_card {
    padding: 1.15rem 1.05rem 1.15rem 1.05rem;
    border-radius: 20px;
  }

  .result-card-body { flex-direction: column; align-items: flex-start; gap: 0.9rem; }
  .gauge { width: 122px; height: 122px; }
  .batch-steps { grid-template-columns: 1fr; }
  .snapshot-stats { grid-template-columns: 1fr; }
  .param-grid { grid-template-columns: 1fr; }
  .result-banner { padding: 1.1rem 1.05rem; border-radius: 18px; }
  .result-banner-main { align-items: flex-start; }
  .insight-hero { padding: 1.1rem 1.05rem; border-radius: 18px; }
  [data-testid="stTabs"] [role="tablist"] { width: 100%; border-radius: 18px; }
  [data-testid="stTabs"] [data-testid="stTab"] { flex: 1 1 auto; padding-left: 0.75rem; padding-right: 0.75rem; }
  .app-footer { align-items: flex-start; flex-direction: column; }
}

/* ==========================================================================
   Dark-surface button overrides (placed late to win specificity ties with the
   generic button styles above)
   ========================================================================== */
.stApp .st-key-hero .stButton > button[data-testid="stBaseButton-primary"] {
  background: linear-gradient(135deg, #7ADCE8 0%, #3FB0C2 100%);
  color: #04203A;
  border: 1px solid rgba(255, 255, 255, 0.24);
  box-shadow: 0 14px 30px rgba(0, 0, 0, 0.24);
}

.stApp .st-key-hero .stButton > button[data-testid="stBaseButton-primary"]:hover {
  background: linear-gradient(135deg, #92E4EE 0%, #4DBED0 100%);
  color: #03192D;
  border-color: rgba(255, 255, 255, 0.34);
  box-shadow: 0 18px 34px rgba(0, 0, 0, 0.28);
}

.stApp .st-key-hero .stButton > button[data-testid="stBaseButton-secondary"] {
  background: rgba(255, 255, 255, 0.08);
  color: #F1FAFF;
  border: 1px solid rgba(255, 255, 255, 0.26);
  box-shadow: none;
}

.stApp .st-key-hero .stButton > button[data-testid="stBaseButton-secondary"]:hover {
  background: rgba(255, 255, 255, 0.15);
  color: #FFFFFF;
  border-color: rgba(255, 255, 255, 0.40);
  box-shadow: none;
}

.stApp .st-key-hero .stButton > button[data-testid="stBaseButton-primary"] p,
.stApp .st-key-hero .stButton > button[data-testid="stBaseButton-secondary"] p {
  color: inherit;
  font-weight: 700;
}

.stApp .st-key-snapshot_card .stButton > button[data-testid="stBaseButton-secondary"] {
  width: 100%;
  border-radius: 999px;
  min-height: 2.75rem;
  font-weight: 700;
  background: linear-gradient(135deg, #7ADCE8 0%, #3FB0C2 100%);
  color: #04203A;
  border: 1px solid rgba(255, 255, 255, 0.22);
  box-shadow: 0 12px 26px rgba(0, 0, 0, 0.22);
}

.stApp .st-key-snapshot_card .stButton > button[data-testid="stBaseButton-secondary"]:hover {
  background: linear-gradient(135deg, #94E5EF 0%, #4DBED0 100%);
  color: #03192D;
  border-color: rgba(255, 255, 255, 0.34);
  box-shadow: 0 14px 28px rgba(0, 0, 0, 0.25);
}

.stApp .st-key-snapshot_card .stButton > button[data-testid="stBaseButton-secondary"] p {
  color: inherit;
  font-weight: 700;
}

@media (prefers-reduced-motion: reduce) {
  html { scroll-behavior: auto; }
  .hero-art .wave-drift-a,
  .hero-art .wave-drift-b,
  .feature-card,
  .stButton > button {
    animation: none !important;
    transition: none !important;
  }
}
"""


def inject_theme() -> None:
    """Inject the global stylesheet once per script run."""

    st.html(f"<style>{_CSS}</style>")


__all__ = ["PALETTE", "inject_theme"]
