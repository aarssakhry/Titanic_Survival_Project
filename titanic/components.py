"""Reusable HTML/SVG building blocks for the Streamlit views."""

from __future__ import annotations

from html import escape
from typing import Any, Iterable, Sequence

import streamlit as st


def render_html(markup: str) -> None:
    """Render trusted component HTML, including inline SVG icons and artwork.

    ``st.html`` sanitises its input with DOMPurify, which strips inline
    ``<svg>`` elements. ``st.markdown(..., unsafe_allow_html=True)`` keeps
    them. Blank lines are removed and indentation is trimmed so the markup is
    treated as one continuous raw-HTML block by the Markdown parser.

    Never pass untrusted input to this helper. All call sites use component
    builders that escape or control their inputs.
    """

    lines = [line.strip() for line in markup.strip().splitlines() if line.strip()]
    st.markdown("\n".join(lines), unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Inline line icons (original, minimal 24px stroke icons)
# ---------------------------------------------------------------------------
_ICON_PATHS: dict[str, str] = {
    "ship": (
        '<path d="M4 14.5 5.6 9.2h12.8L20 14.5"/>'
        '<path d="M7 9.2V6.8h10v2.4"/><path d="M9.5 6.8V4.4h5v2.4"/>'
        '<path d="M3 15.2c1.2 0 1.8.8 3 .8s1.8-.8 3-.8 1.8.8 3 .8 1.8-.8 3-.8 1.8.8 3 .8 1.8-.8 3-.8"/>'
        '<path d="M4.6 18.6c1.1 0 1.6.7 2.7.7s1.6-.7 2.7-.7 1.6.7 2.7.7 1.6-.7 2.7-.7 1.6.7 2.7.7 1.6-.7 2.9-.7"/>'
    ),
    "compass": (
        '<circle cx="12" cy="12" r="9"/>'
        '<path d="m15.8 8.2-2.1 5.5-5.5 2.1 2.1-5.5 5.5-2.1Z"/>'
    ),
    "chart": '<path d="M4 19h16"/><path d="M6.5 15.5 10.5 11l3 2 4.5-5.5"/><path d="M15.5 7.5H18V10"/>',
    "scale": (
        '<path d="M12 4v16M7.5 20h9M5 7h14"/>'
        '<path d="M6.2 7 3.2 13.2a3 3 0 0 0 6 0L6.2 7ZM17.8 7l-3 6.2a3 3 0 0 0 6 0L17.8 7Z"/>'
    ),
    "users": (
        '<path d="M15.5 20v-1.4a4 4 0 0 0-4-4H6.5a4 4 0 0 0-4 4V20"/>'
        '<circle cx="9" cy="7" r="3.4"/>'
        '<path d="M21.5 20v-1.4a4 4 0 0 0-3-3.85"/><path d="M15.5 3.7a3.4 3.4 0 0 1 0 6.6"/>'
    ),
    "upload": '<path d="M12 15.5V4.2M7.2 9 12 4.2 16.8 9"/><path d="M4.2 15.8v2.4a1.6 1.6 0 0 0 1.6 1.6h12.4a1.6 1.6 0 0 0 1.6-1.6v-2.4"/>',
    "download": '<path d="M12 4v11.3M7.2 10.6 12 15.4l4.8-4.8"/><path d="M4.2 15.8v2.4a1.6 1.6 0 0 0 1.6 1.6h12.4a1.6 1.6 0 0 0 1.6-1.6v-2.4"/>',
    "lock": '<rect x="5" y="10.5" width="14" height="9.5" rx="2.2"/><path d="M8.2 10.5V8a3.8 3.8 0 0 1 7.6 0v2.5"/><path d="M12 14.3v2.2"/>',
    "check": '<circle cx="12" cy="12" r="9"/><path d="m8 12.2 2.7 2.7 5.3-5.5"/>',
    "alert": '<path d="M12 3.6 21.2 19.5H2.8L12 3.6Z"/><path d="M12 9.2v4.6"/><path d="M12 16.6v.2"/>',
    "info": '<circle cx="12" cy="12" r="9"/><path d="M12 11v5.2"/><path d="M12 7.6v.2"/>',
    "sparkles": (
        '<path d="M11 4.2 12.7 8.8 17.3 10.5 12.7 12.2 11 16.8 9.3 12.2 4.7 10.5 9.3 8.8 11 4.2Z"/>'
        '<path d="m18.2 14.2.8 2.1 2.1.8-2.1.8-.8 2.1-.8-2.1-2.1-.8 2.1-.8.8-2.1Z"/>'
    ),
    "shield": '<path d="M12 3.2 19 6v5.3c0 4.5-2.9 8.1-7 9.7-4.1-1.6-7-5.2-7-9.7V6l7-2.8Z"/><path d="m8.8 11.8 2.2 2.2 4.2-4.4"/>',
    "database": '<ellipse cx="12" cy="5.8" rx="7.2" ry="2.8"/><path d="M4.8 5.8v6.2c0 1.55 3.2 2.8 7.2 2.8s7.2-1.25 7.2-2.8V5.8"/><path d="M4.8 12v6.2c0 1.55 3.2 2.8 7.2 2.8s7.2-1.25 7.2-2.8V12"/>',
    "activity": '<path d="M3 12h4l2.3-6.2 4.2 12.4L15.8 12H21"/>',
    "layers": '<path d="m12 3.5 8.5 4.4L12 12.3 3.5 7.9 12 3.5Z"/><path d="m3.5 12 8.5 4.4 8.5-4.4"/><path d="m3.5 16.1 8.5 4.4 8.5-4.4"/>',
    "route": '<circle cx="6" cy="18" r="2.2"/><circle cx="18" cy="6" r="2.2"/><path d="M8.2 18h4.6a3.2 3.2 0 0 0 3.2-3.2v-1.1a3.2 3.2 0 0 0-3.2-3.2h-1.6a3.2 3.2 0 0 1-3.2-3.2V6.2"/>',
    "file": '<path d="M6.5 3.5h7.2l4.8 4.8v11.2a1 1 0 0 1-1 1h-11a1 1 0 0 1-1-1v-15a1 1 0 0 1 1-1Z"/><path d="M13.5 3.7v4.8h4.8"/><path d="M9 12.5h6M9 16h4.5"/>',
    "target": '<circle cx="12" cy="12" r="8.8"/><circle cx="12" cy="12" r="4.7"/><circle cx="12" cy="12" r="1.1" fill="currentColor" stroke="none"/>',
    "split": '<path d="M4 8h4.2c1.4 0 2.7.7 3.5 1.9l.6.9"/><path d="M4 16h4.2c1.4 0 2.7-.7 3.5-1.9l.6-.9"/><path d="m14.8 7 3 3-3 3"/><path d="m14.8 11 3 3-3 3"/>',
    "anchor": '<circle cx="12" cy="5.2" r="2.2"/><path d="M12 7.4V21M5 13H3.2c0 4.2 3.7 7.2 8.8 7.2s8.8-3 8.8-7.2H19M8.5 10.5h7"/>',
    "waves": '<path d="M3 8.5c1.5 0 2.2-1 3.8-1s2.2 1 3.7 1 2.2-1 3.8-1 2.2 1 3.7 1 2.3-1 3.8-1"/><path d="M3 13c1.5 0 2.2-1 3.8-1s2.2 1 3.7 1 2.2-1 3.8-1 2.2 1 3.7 1 2.3-1 3.8-1"/><path d="M3 17.5c1.5 0 2.2-1 3.8-1s2.2 1 3.7 1 2.2-1 3.8-1 2.2 1 3.7 1 2.3-1 3.8-1"/>',
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7.2V12l3.2 2"/>',
    "book": '<path d="M4 5.5A2.5 2.5 0 0 1 6.5 3H20v16.5H6.5A2.5 2.5 0 0 0 4 22V5.5Z"/><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M8 7.5h8M8 11h5"/>',
}


def icon(name: str, size: int = 20) -> str:
    """Return an inline SVG icon using ``currentColor``."""

    paths = _ICON_PATHS.get(name, _ICON_PATHS["info"])
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" '
        f'fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" '
        f'stroke-linejoin="round" aria-hidden="true" focusable="false">{paths}</svg>'
    )


def brand_mark_svg() -> str:
    """Small currentColor compass mark used in the footer."""

    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" aria-hidden="true">'
        '<circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="1.5" opacity=".75"/>'
        '<path d="M12 3.4 14.3 9.7 20.6 12l-6.3 2.3L12 20.6 9.7 14.3 3.4 12l6.3-2.3L12 3.4Z" fill="currentColor"/>'
        '<path d="M12 3.4 14.3 9.7 20.6 12l-6.3 2.3L12 20.6V3.4Z" fill="currentColor" opacity=".55"/>'
        '<circle cx="12" cy="12" r="1.6" fill="#071C33"/>'
        "</svg>"
    )


# ---------------------------------------------------------------------------
# Hero artwork
# ---------------------------------------------------------------------------
def hero_art_svg() -> str:
    """Original moonlit ocean-liner illustration for the Overview hero."""

    funnel_group = "".join(
        f'<use href="#ha-funnel-shape" x="{offset}"/>' for offset in (0, 47, 94, 141)
    )

    porthole_xs = list(range(122, 448, 22))
    portholes = []
    for index, x in enumerate(porthole_xs):
        if x > 430:
            continue
        lit = index % 3 != 1
        fill = "#F0C982" if lit else "#0B3358"
        opacity = ".95" if lit else ".42"
        portholes.append(f'<circle cx="{x}" cy="294" r="2.5" fill="{fill}" opacity="{opacity}"/>')
    lower_portholes = []
    for index, x in enumerate(range(146, 414, 30)):
        fill = "#F0C982" if index % 2 == 0 else "#0B3358"
        opacity = ".82" if index % 2 == 0 else ".36"
        lower_portholes.append(f'<circle cx="{x}" cy="307" r="2" fill="{fill}" opacity="{opacity}"/>')

    deck_windows = []
    for index, x in enumerate(range(157, 434, 16)):
        lit = index in (2, 7, 11, 15)
        fill = "#F0C982" if lit else "#0D3559"
        opacity = ".9" if lit else ".55"
        deck_windows.append(
            f'<rect x="{x}" y="247" width="6" height="4.6" rx="1.4" fill="{fill}" opacity="{opacity}"/>'
        )
    upper_windows = []
    for index, x in enumerate(range(192, 398, 17)):
        # Leave room visually for the funnels that sit in front.
        upper_windows.append(
            f'<rect x="{x}" y="234.2" width="4.4" height="3.2" rx="1" fill="#0D3559" opacity=".45"/>'
        )

    stars = [
        (48, 64, 1.8, 0.7),
        (86, 108, 1.1, 0.5),
        (126, 48, 1.3, 0.65),
        (166, 92, 1.0, 0.45),
        (214, 44, 1.5, 0.6),
        (268, 78, 1.1, 0.5),
        (312, 38, 1.7, 0.7),
        (498, 52, 1.2, 0.65),
        (528, 104, 1.5, 0.5),
        (472, 198, 1.0, 0.45),
        (58, 142, 1.2, 0.45),
        (344, 118, 0.9, 0.4),
    ]
    star_group = "".join(
        f'<circle cx="{x}" cy="{y}" r="{r}" fill="#DDF4FC" opacity="{o}"/>'
        for x, y, r, o in stars
    )

    return f"""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 560 430" fill="none" role="img" aria-label="A moonlit ocean liner sailing across layered blue waves">
  <defs>
    <radialGradient id="ha-glow" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(426 108) rotate(90) scale(172)">
      <stop stop-color="#9CE6F0" stop-opacity=".55"/>
      <stop offset=".55" stop-color="#5CC8D7" stop-opacity=".12"/>
      <stop offset="1" stop-color="#5CC8D7" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="ha-moon" x1="390" y1="62" x2="472" y2="160" gradientUnits="userSpaceOnUse">
      <stop stop-color="#FCFEFF"/>
      <stop offset="1" stop-color="#A9E2EE"/>
    </linearGradient>
    <linearGradient id="ha-funnel" x1="199" y1="172" x2="228" y2="244" gradientUnits="userSpaceOnUse">
      <stop stop-color="#FBFEFF"/>
      <stop offset=".6" stop-color="#D5ECF7"/>
      <stop offset="1" stop-color="#A7D3E6"/>
    </linearGradient>
    <linearGradient id="ha-hull" x1="180" y1="258" x2="360" y2="330" gradientUnits="userSpaceOnUse">
      <stop stop-color="#FCFEFF"/>
      <stop offset=".52" stop-color="#D8EEF8"/>
      <stop offset="1" stop-color="#9BCDE2"/>
    </linearGradient>
    <radialGradient id="ha-sea-glow" cx="50%" cy="50%" r="50%">
      <stop stop-color="#5CC8D7" stop-opacity=".24"/>
      <stop offset=".55" stop-color="#1F78BD" stop-opacity=".16"/>
      <stop offset="1" stop-color="#0F4C81" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="ha-wave-back" x1="280" y1="322" x2="280" y2="364" gradientUnits="userSpaceOnUse">
      <stop stop-color="#6AD3E0" stop-opacity=".55"/>
      <stop offset="1" stop-color="#1D74A8" stop-opacity=".25"/>
    </linearGradient>
    <linearGradient id="ha-wave-mid" x1="280" y1="340" x2="280" y2="386" gradientUnits="userSpaceOnUse">
      <stop stop-color="#2F8FC2" stop-opacity=".64"/>
      <stop offset="1" stop-color="#0D4475" stop-opacity=".46"/>
    </linearGradient>
    <linearGradient id="ha-wave-front" x1="280" y1="368" x2="280" y2="420" gradientUnits="userSpaceOnUse">
      <stop stop-color="#125A92" stop-opacity=".72"/>
      <stop offset="1" stop-color="#061F38" stop-opacity=".55"/>
    </linearGradient>
    <g id="ha-funnel-shape">
      <path d="M192 244 199.5 172H226L233 244Z" fill="url(#ha-funnel)"/>
      <path d="M199.5 172H226L227.4 182.5H198.1Z" fill="#08243F"/>
      <path d="M194.9 203.5H230.1L231.1 210.5H193.9Z" fill="#D9B36D"/>
      <path d="M219 172H226L233 244H224.5Z" fill="#5D9FBE" opacity=".38"/>
    </g>
  </defs>

  <!-- night sky -->
  <circle cx="426" cy="108" r="172" fill="url(#ha-glow)"/>
  <circle cx="426" cy="108" r="52" fill="url(#ha-moon)"/>
  <circle cx="406" cy="94" r="8" fill="#9DD8E7" opacity=".32"/>
  <circle cx="440" cy="126" r="12" fill="#9DD8E7" opacity=".25"/>
  <circle cx="443" cy="86" r="4.5" fill="#A6DDEB" opacity=".28"/>
  {star_group}
  <path d="M300 56l2.2 6.8 6.8 2.2-6.8 2.2-2.2 6.8-2.2-6.8-6.8-2.2 6.8-2.2 2.2-6.8Z" fill="#C5EEF6" opacity=".85"/>
  <path d="M104 116l1.7 5.3 5.3 1.7-5.3 1.7-1.7 5.3-1.7-5.3-5.3-1.7 5.3-1.7 1.7-5.3Z" fill="#BFEAF4" opacity=".7"/>

  <!-- faint nautical chart ring -->
  <g stroke="#9CDCEA" stroke-opacity=".20">
    <circle cx="104" cy="136" r="46" stroke-dasharray="2 8"/>
    <path d="M104 78v13M104 181v13M46 136h13M149 136h13"/>
    <path d="M78 110l8 8M130 162l8 8M130 110l-8 8M78 162l8-8"/>
  </g>

  <!-- distant swell -->
  <g class="wave-drift-b">
    <path d="M0 319C70 308 122 327 192 318 262 309 304 326 372 318 444 309 502 324 560 314V346H0V319Z" fill="#1A5C8E" opacity=".28"/>
  </g>

  <!-- ocean liner -->
  <g>
    <!-- rigging -->
    <g stroke="#DDF3FB" stroke-width="1" opacity=".36">
      <path d="M142 172 488 258"/>
      <path d="M142 172 66 258"/>
      <path d="M430 182 488 258"/>
      <path d="M142 172 430 182"/>
    </g>

    <!-- masts -->
    <g stroke="#E7F6FC" stroke-width="2.2" stroke-linecap="round">
      <path d="M142 172V262"/>
      <path d="M430 182V262"/>
    </g>
    <g stroke="#D4EDF8" stroke-width="2" stroke-linecap="round" opacity=".9">
      <path d="M133 184h18M422 194h16"/>
      <path d="M137 206h10M426 218h8"/>
    </g>
    <path d="M430 182 456 188 430 195Z" fill="#5CC8D7" opacity=".92"/>

    <!-- deckhouses -->
    <rect x="148" y="240" width="292" height="19" rx="4" fill="#D5EBF6"/>
    <rect x="180" y="230" width="226" height="13" rx="3" fill="#E9F6FC"/>
    {''.join(upper_windows)}
    {''.join(deck_windows)}
    <path d="M150 241.2H438" stroke="#FFFFFF" stroke-width="1.4" opacity=".85"/>

    <!-- funnels -->
    {funnel_group}

    <!-- hull -->
    <path d="M58 258H490C482 286 454 308 408 320L170 320C120 318 84 300 58 275 54 268 54 262 58 258Z" fill="url(#ha-hull)"/>
    <path d="M58 258H490" stroke="#FFFFFF" stroke-width="2.2" opacity=".95"/>
    <path d="M74 279C150 291 360 294 474 268" stroke="#1D6398" stroke-opacity=".22" stroke-width="3" stroke-linecap="round"/>
    <path d="M490 258C482 286 454 308 408 320" stroke="#FFFFFF" stroke-opacity=".58" stroke-width="1.5"/>
    {''.join(portholes)}
    {''.join(lower_portholes)}

    <!-- anchor detail near the bow -->
    <g stroke="#2A6D9E" stroke-opacity=".42" stroke-width="1.6" stroke-linecap="round">
      <path d="M453 278v13"/>
      <path d="M447.5 286.5a5.5 5.5 0 0 0 11 0"/>
      <path d="M449.5 281.5h7"/>
    </g>
  </g>

  <!-- soft sea glow + layered wave ribbons in front of the hull -->
  <ellipse cx="280" cy="358" rx="268" ry="56" fill="url(#ha-sea-glow)"/>
  <g class="wave-drift-a">
    <path d="M22 342C76 323 124 348 186 338 248 328 290 347 356 337 420 327 472 341 540 328 498 352 438 355 368 359 300 363 248 350 184 359 126 367 76 351 22 342Z" fill="url(#ha-wave-back)"/>
  </g>
  <g class="wave-drift-b">
    <path d="M38 358C98 341 148 366 214 355 282 344 328 363 394 353 458 343 502 356 550 346 510 371 454 377 388 380 320 383 270 366 206 377 146 387 96 370 38 358Z" fill="url(#ha-wave-mid)"/>
  </g>
  <g class="wave-drift-a">
    <path d="M66 386C128 369 180 393 244 382 308 371 352 391 416 381 468 373 502 383 534 376 500 404 448 412 390 414 326 416 276 398 214 409 156 419 112 403 66 386Z" fill="url(#ha-wave-front)"/>
  </g>

  <!-- foam lines and bow spray -->
  <g stroke="#B7ECF4" stroke-linecap="round">
    <path d="M56 340C96 329 134 347 178 339" stroke-width="1.8" opacity=".55"/>
    <path d="M252 340C298 330 334 346 382 339" stroke-width="1.6" opacity=".42"/>
    <path d="M420 341C456 333 486 342 516 335" stroke-width="1.5" opacity=".36"/>
    <path d="M84 366C140 355 192 374 250 364" stroke-width="1.8" opacity=".42"/>
    <path d="M340 362C388 352 436 369 484 360" stroke-width="1.7" opacity=".36"/>
    <path d="M146 398C206 384 264 407 330 393" stroke-width="2" opacity=".4"/>
    <path d="M410 394C454 384 492 397 520 389" stroke-width="1.7" opacity=".3"/>
  </g>
  <g fill="#D8F6FB">
    <circle cx="490" cy="318" r="2.2" opacity=".85"/>
    <circle cx="500" cy="308" r="1.5" opacity=".7"/>
    <circle cx="509" cy="319" r="1.2" opacity=".6"/>
    <circle cx="482" cy="327" r="1.4" opacity=".6"/>
  </g>
</svg>
"""


# ---------------------------------------------------------------------------
# HTML builders
# ---------------------------------------------------------------------------
def page_header(kicker: str, title: str, subtitle: str) -> str:
    return (
        '<div class="page-head">'
        f'<div class="eyebrow">{escape(kicker)}</div>'
        f'<div class="page-title" role="heading" aria-level="1">{escape(title)}</div>'
        f'<p class="page-sub">{escape(subtitle)}</p>'
        "</div>"
    )


def section_head(kicker: str, title: str, lead: str = "", *, compact: bool = False, brass: bool = False) -> str:
    eyebrow_class = "eyebrow brass" if brass else "eyebrow"
    lead_html = f'<p class="section-lead">{escape(lead)}</p>' if lead else ""
    return (
        f'<div class="section-head{" compact" if compact else ""}">'
        f'<div class="{eyebrow_class}">{escape(kicker)}</div>'
        f'<div class="section-title" role="heading" aria-level="2">{escape(title)}</div>'
        f"{lead_html}"
        "</div>"
    )


def stat_grid(items: Sequence[dict[str, Any]], columns: int = 4, *, tight: bool = False) -> str:
    cards = []
    for item in items:
        tone = item.get("tone", "")
        icon_html = icon(item["icon"], 18) if item.get("icon") else ""
        cards.append(
            '<div class="stat-card">'
            '<div class="stat-top">'
            f'<span class="stat-label">{escape(str(item["label"]))}</span>'
            f'<span class="stat-icon {escape(tone)}">{icon_html}</span>'
            "</div>"
            f'<div class="stat-value">{escape(str(item["value"]))}</div>'
            f'<div class="stat-helper">{escape(str(item.get("helper", "")))}</div>'
            "</div>"
        )
    return (
        f'<div class="stat-grid cols-{columns}{" tight" if tight else ""}">'
        + "".join(cards)
        + "</div>"
    )


def feature_cards(
    items: Sequence[dict[str, Any]],
    columns: int = 3,
    *,
    compact: bool = False,
) -> str:
    cards = []
    for item in items:
        tone = item.get("tone", "")
        kicker = item.get("kicker", "")
        kicker_class = "mini-kicker"
        if tone in ("aqua", "brass"):
            kicker_class += f" {tone}"
        kicker_html = f'<div class="{kicker_class}">{escape(kicker)}</div>' if kicker else ""
        cards.append(
            f'<article class="feature-card{" compact" if compact else ""}">'
            f'<div class="icon-badge {escape(tone)}">{icon(item.get("icon", "sparkles"), 22)}</div>'
            f"{kicker_html}"
            f"<h3>{escape(item['title'])}</h3>"
            f"<p>{escape(item['body'])}</p>"
            "</article>"
        )
    return f'<div class="card-grid cols-{columns}">' + "".join(cards) + "</div>"


def callout(title: str, body: str, *, icon_name: str = "info", tone: str = "") -> str:
    """Trusted HTML callout. ``body`` may contain simple markup."""

    return (
        f'<div class="callout {escape(tone)}">'
        f'<div class="callout-icon">{icon(icon_name, 18)}</div>'
        f'<div class="callout-body"><h4>{escape(title)}</h4><p>{body}</p></div>'
        "</div>"
    )


def badge(text: str, tone: str = "gold", icon_name: str | None = None) -> str:
    icon_html = icon(icon_name, 12) if icon_name else ""
    return f'<span class="badge badge-{escape(tone)}">{icon_html}{escape(text)}</span>'


def data_table(
    headers: Sequence[str],
    rows: Iterable[Sequence[str]],
    *,
    highlight: Sequence[int] | None = None,
) -> str:
    """Build a styled table. Cell values are trusted HTML strings."""

    highlight_set = set(highlight or [])
    head = "".join(f"<th>{escape(header)}</th>" for header in headers)
    body_rows = []
    for row_index, row in enumerate(rows):
        row_class = ' class="highlight"' if row_index in highlight_set else ""
        cells = "".join(f"<td>{cell}</td>" for cell in row)
        body_rows.append(f"<tr{row_class}>{cells}</tr>")
    return (
        '<div class="table-wrap"><table class="data-table">'
        f"<thead><tr>{head}</tr></thead>"
        f"<tbody>{''.join(body_rows)}</tbody>"
        "</table></div>"
    )


def sidebar_status_html(bundle: dict[str, Any]) -> str:
    recommended = bundle["recommended_model"]
    cv = bundle["metrics"][recommended]["cv"]
    test = bundle["metrics"][recommended]["test"]
    return (
        '<div class="side-status">'
        '<div class="side-status-top">'
        '<span class="side-eyebrow">Recommended model</span>'
        '<span class="side-live"><span class="side-live-dot"></span>Live</span>'
        "</div>"
        f'<div class="side-model">{escape(recommended)}</div>'
        f'<div class="side-row"><span>5-fold CV F1</span><b>{cv["f1_mean"] * 100:.1f}%</b></div>'
        f'<div class="side-row"><span>Test ROC-AUC</span><b>{test["roc_auc"] * 100:.1f}%</b></div>'
        f'<div class="side-row"><span>Test F1</span><b>{test["f1"] * 100:.1f}%</b></div>'
        "</div>"
        '<div class="side-note">Educational project &middot; Predictions describe patterns in '
        "historical data, not certainty about any individual.</div>"
    )


def footer_html() -> str:
    return (
        '<div class="app-footer">'
        f'<div class="footer-brand" style="color:#0F4C81">{brand_mark_svg()}'
        '<span>Titanic Survival Predictor</span></div>'
        '<div class="footer-note">Built with Streamlit &middot; Logistic Regression &amp; Random Forest '
        "&middot; Educational use only &mdash; predictions are historical estimates, not certainty.</div>"
        "</div>"
    )


def setup_error_html(error_message: str) -> str:
    """Branded setup screen shown when the model bundle cannot be loaded."""

    return (
        '<div class="setup-wrap"><div class="setup-card">'
        '<div class="eyebrow light no-line">Titanic Survival Predictor</div>'
        '<div class="setup-title" role="heading" aria-level="1">The ship isn&rsquo;t ready to sail yet.</div>'
        "<p>The app could not load a trained model bundle. Train the two models from the "
        "project folder, then refresh this page.</p>"
        '<code class="setup-code">python titanic_group_project.py\nstreamlit run app.py</code>'
        "<p>Make sure <b>data/train.csv</b> exists first (the Kaggle Titanic training file). "
        "Training writes <b>artifacts/titanic_bundle.joblib</b>, which the app loads.</p>"
        f'<div class="setup-error">{escape(error_message)}</div>'
        "</div></div>"
    )


__all__ = [
    "badge",
    "brand_mark_svg",
    "callout",
    "data_table",
    "feature_cards",
    "footer_html",
    "hero_art_svg",
    "icon",
    "page_header",
    "render_html",
    "section_head",
    "setup_error_html",
    "sidebar_status_html",
    "stat_grid",
]
