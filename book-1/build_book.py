#!/usr/bin/env python3
"""
Build the complete illustrated children's book "Short Big Words: It's Getting Dark"
from a single canonical spread layout into three deliverables in docs/downloads/:

  1. Short_Big_Words_Reader_Spreads.pdf  — Trimmed 8.5"x8.5" covers & half-title/colophon
                                           + 17"x8.5" panoramic facing spreads (screen reading)
  2. Short_Big_Words_Lulu_Interior.pdf   — 32 single pages @ 8.75"x8.75" (0.125" full bleed
                                           all 4 sides, no crop marks, Lulu Press POD ready)
  3. Short_Big_Words_Cover.pdf           — 1-page 19"x10.25" Lulu Press Hardcover Casewrap
                                           full-wrap cover (0.625" wrap, 0.25" spine, direct upload)

Usage:
    press-python book-1/build_book.py
"""
import os

from harness_press import (
    LULU_85X85_CW_32,
    SPINE_SHADOW_COMPACT,
    build_casewrap_cover_html,
    build_lulu_interior_html,
    build_reader_html,
    casewrap_data_uri,
    compile_pdf,
    font_face_css,
    preflight_pdf,
    speech_bubble as _press_speech_bubble,
    spread_css_base,
    uri,
)
from harness_press.preflight import format_preflight_summary

ROOT = os.path.dirname(os.path.abspath(__file__))
ILLUS = os.path.join(ROOT, "illustrations")
FONTS = os.path.join(ROOT, "fonts")
OUT_DIR = os.path.normpath(os.path.join(ROOT, "..", "docs", "downloads"))
os.makedirs(OUT_DIR, exist_ok=True)

SPEC = LULU_85X85_CW_32
READER_PDF = os.path.join(OUT_DIR, "Short_Big_Words_Reader_Spreads.pdf")
LULU_PDF = os.path.join(OUT_DIR, "Short_Big_Words_Lulu_Interior.pdf")
COVER_PDF = os.path.join(OUT_DIR, "Short_Big_Words_Cover.pdf")

# Core 5 Short Big Words highlighted subtly in bold weight inside dialogue
CORE_WORDS = ("clarify", "assume", "know", "intend", "imply")


def img_uri(filename: str) -> str:
    return uri(ILLUS, filename)


def speech_bubble(
    text: str,
    speaker: str,
    x_in: float,
    y_in: float,
    max_w_in: float = 4.2,
    tail: str = "down-left",
    font_pt: float = 20.5,
    night: bool = False,
    highlight_core: bool = False,
    align: str = "left",
) -> str:
    """Book 1 speech bubble positioned in canonical 17.25"x8.75" spread inches."""
    return _press_speech_bubble(
        text,
        speaker,
        x_in,
        y_in,
        max_w_in=max_w_in,
        tail=tail,
        font_pt=font_pt,
        align=align,
        night=night,
        highlight_words=CORE_WORDS if highlight_core else (),
    )


def thought_cloud(
    speaker: str,
    x_in: float,
    y_in: float,
    w_in: float = 2.75,
    h_in: float = 2.0,
    icon_file: str = "",
    icon_scale: float = 0.62,
    question_mark: bool = False,
    side_q: bool = False,
    trail: str = "down-center",
    merged: bool = False,
    night: bool = False,
) -> str:
    """
    Hand-crafted scalloped dashed vector thought cloud with descending thought-dot trail
    and optional transparent cutout spot icon or centered '?' inside.
    """
    if merged:
        stroke = "#7DB399" if night else "#4E7A65"
        fill = "rgba(244, 247, 239, 0.96)" if night else "rgba(242, 245, 236, 0.94)"
    elif speaker == "pip":
        stroke = "#6090BF" if night else "#2F5D8C"
        fill = "rgba(236, 243, 250, 0.96)" if night else "rgba(232, 240, 246, 0.94)"
    else:
        stroke = "#E0866B" if night else "#B85233"
        fill = "rgba(250, 238, 233, 0.96)" if night else "rgba(248, 234, 228, 0.94)"

    # Scalloped cloud silhouette using explicit pixel dimensions (WeasyPrint requires explicit width/height on inline SVG)
    px_w = int(round(w_in * 96))
    px_h = int(round(h_in * 96))
    pip_s = "#8CB3D9" if night else "#2F5D8C"
    kit_s = "#E0866B" if night else "#B85233"
    if merged:
        cloud_svg = f"""
        <svg class="cloud-svg" width="{px_w}" height="{px_h}" viewBox="0 0 320 205">
          <ellipse cx="122" cy="96" rx="102" ry="68" fill="rgba(232,240,246,0.52)" stroke="{pip_s}" stroke-width="2.2" stroke-dasharray="7 6" stroke-linecap="round"/>
          <ellipse cx="198" cy="96" rx="102" ry="68" fill="rgba(248,234,228,0.52)" stroke="{kit_s}" stroke-width="2.2" stroke-dasharray="7 6" stroke-linecap="round"/>
          <path d="M 88,154 C 52,156 30,130 38,100 C 32,70 58,42 94,48 C 110,20 156,16 178,38 C 204,18 248,26 258,56 C 288,60 296,94 278,120 C 286,144 260,162 232,154 C 210,168 176,168 158,156 C 138,168 106,166 88,154 Z"
                fill="{fill}" stroke="{stroke}" stroke-width="2.8" stroke-dasharray="8 5" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>"""
    else:
        cloud_svg = f"""
        <svg class="cloud-svg" width="{px_w}" height="{px_h}" viewBox="0 0 280 195">
          <path d="M 68,150 C 34,152 16,126 26,96 C 18,64 46,38 82,46 C 98,18 144,14 166,38 C 194,20 236,34 242,66 C 266,76 266,114 244,132 C 242,154 212,162 188,152 C 166,166 130,166 112,154 C 96,162 78,158 68,150 Z"
                fill="{fill}" stroke="{stroke}" stroke-width="2.8" stroke-dasharray="8 5.5" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>"""

    # Thought dots leading from cloud toward character head
    trail_svg = ""
    if trail == "down-left":
        trail_svg = f"""
        <svg class="cloud-trail" style="left:16%; top:93%;" width="56" height="58" viewBox="0 0 56 58">
          <circle cx="40" cy="10" r="8" fill="{fill}" stroke="{stroke}" stroke-width="2.2" stroke-dasharray="4 3"/>
          <circle cx="24" cy="29" r="5.5" fill="{fill}" stroke="{stroke}" stroke-width="2"/>
          <circle cx="12" cy="46" r="3.5" fill="{fill}" stroke="{stroke}" stroke-width="1.8"/>
        </svg>"""
    elif trail == "down-right":
        trail_svg = f"""
        <svg class="cloud-trail" style="right:16%; top:93%;" width="56" height="58" viewBox="0 0 56 58">
          <circle cx="16" cy="10" r="8" fill="{fill}" stroke="{stroke}" stroke-width="2.2" stroke-dasharray="4 3"/>
          <circle cx="32" cy="29" r="5.5" fill="{fill}" stroke="{stroke}" stroke-width="2"/>
          <circle cx="44" cy="46" r="3.5" fill="{fill}" stroke="{stroke}" stroke-width="1.8"/>
        </svg>"""
    elif trail == "down-center":
        trail_svg = f"""
        <svg class="cloud-trail" style="left:50%; margin-left:-20px; top:93%;" width="40" height="54" viewBox="0 0 40 54">
          <circle cx="20" cy="10" r="8" fill="{fill}" stroke="{stroke}" stroke-width="2.2" stroke-dasharray="4 3"/>
          <circle cx="20" cy="29" r="5.5" fill="{fill}" stroke="{stroke}" stroke-width="2"/>
          <circle cx="20" cy="44" r="3.5" fill="{fill}" stroke="{stroke}" stroke-width="1.8"/>
        </svg>"""
    elif trail == "twin":
        trail_svg = f"""
        <svg class="cloud-trail" style="left:50%; margin-left:-54px; top:92%;" width="108" height="52" viewBox="0 0 108 52">
          <circle cx="32" cy="10" r="7" fill="rgba(232,240,246,0.95)" stroke="{pip_s}" stroke-width="2.2"/>
          <circle cx="22" cy="29" r="4.5" fill="rgba(232,240,246,0.95)" stroke="{pip_s}" stroke-width="2"/>
          <circle cx="76" cy="10" r="7" fill="rgba(248,234,228,0.95)" stroke="{kit_s}" stroke-width="2.2"/>
          <circle cx="86" cy="29" r="4.5" fill="rgba(248,234,228,0.95)" stroke="{kit_s}" stroke-width="2"/>
        </svg>"""

    inner = ""
    if icon_file:
        pct = int(icon_scale * 100)
        inner = f'<img class="cloud-icon" src="{img_uri(icon_file)}" style="max-width:{pct}%; max-height:{pct}%;"/>'
    elif question_mark:
        inner = f'<div class="cloud-q" style="color:{stroke};">?</div>'

    side_q_html = ""
    if side_q:
        side_q_html = f'<div class="cloud-side-q" style="color:{stroke};">?</div>'

    return f"""
    <div class="thought-cloud" style="left:{x_in:.3f}in; top:{y_in:.3f}in; width:{w_in:.3f}in; height:{h_in:.3f}in;">
      {cloud_svg}
      <div class="cloud-inner">{inner}</div>
      {side_q_html}
      {trail_svg}
    </div>"""


def pop_burst(x_in: float, y_in: float, size_in: float = 2.05) -> str:
    """Playful vector POP! starburst where Kit's thought cloud vanishes."""
    return f"""
    <div class="pop-burst" style="left:{x_in:.3f}in; top:{y_in:.3f}in; width:{size_in:.3f}in; height:{size_in:.3f}in;">
      <svg viewBox="0 0 200 200" width="100%" height="100%">
        <g stroke="#B85233" stroke-width="3.2" stroke-linecap="round" fill="none">
          <line x1="100" y1="14" x2="100" y2="38"/>
          <line x1="100" y1="162" x2="100" y2="186"/>
          <line x1="14" y1="100" x2="38" y2="100"/>
          <line x1="162" y1="100" x2="186" y2="100"/>
          <line x1="38" y1="38" x2="56" y2="56"/>
          <line x1="144" y1="144" x2="162" y2="162"/>
          <line x1="162" y1="38" x2="144" y2="56"/>
          <line x1="56" y1="144" x2="38" y2="162"/>
          <circle cx="100" cy="100" r="54" stroke-dasharray="3 11" stroke-width="2.6" opacity="0.72"/>
        </g>
        <g fill="#B85233" opacity="0.65">
          <circle cx="64" cy="26" r="3.5"/>
          <circle cx="144" cy="28" r="3"/>
          <circle cx="174" cy="70" r="3.5"/>
          <circle cx="28" cy="132" r="3"/>
          <circle cx="136" cy="174" r="3.5"/>
          <circle cx="58" cy="168" r="2.8"/>
        </g>
      </svg>
      <div class="pop-word">POP!</div>
    </div>"""


def loop_arrow_svg(x_in: float, y_in: float, size_in: float = 1.05) -> str:
    """Delicate playful circular dotted arrow for Spread 6's comedy loop."""
    return f"""
    <div style="position:absolute; left:{x_in:.3f}in; top:{y_in:.3f}in; width:{size_in:.3f}in; height:{size_in:.3f}in;">
      <svg viewBox="0 0 110 110" width="100%" height="100%">
        <path d="M 55,16 A 39,39 0 1,1 21.23,74.50" fill="none" stroke="#5D6B82" stroke-width="2.4" stroke-dasharray="5 5" stroke-linecap="round"/>
        <path d="M 17.3,84.7 L 21.23,74.50 L 31.9,80.6" fill="none" stroke="#5D6B82" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
      </svg>
    </div>"""


def firefly_mark_svg(size_px: int = 58) -> str:
    """Minimalist tiny ink firefly with layered warm golden glow for p. 32 & back cover."""
    return f"""
    <svg width="{size_px}" height="{size_px}" viewBox="0 0 64 64">
      <circle cx="32" cy="36" r="27" fill="#F2C14E" opacity="0.16"/>
      <circle cx="32" cy="36" r="18" fill="#F2C14E" opacity="0.28"/>
      <circle cx="32" cy="36" r="10" fill="#F5CA5C" opacity="0.52"/>
      <circle cx="32" cy="36" r="4.6" fill="#F6D063"/>
      <ellipse cx="32" cy="32" rx="3.2" ry="5.2" fill="none" stroke="#232220" stroke-width="1.6"/>
      <path d="M 30,29 C 22,22 20,30 29,33" fill="#FAF6EE" stroke="#232220" stroke-width="1.4"/>
      <path d="M 34,29 C 42,22 44,30 35,33" fill="#FAF6EE" stroke="#232220" stroke-width="1.4"/>
    </svg>"""


# ==============================================================================
# CANONICAL PAGE & SPREAD BUILDERS
# All coordinates inside 17.25" x 8.75" (spreads) or 8.75" x 8.75" (single pages)
# Bleed = 0.125" on every outer edge. Spine fold on spreads = x: 8.625".
# Live text safe zones:
#   Verso (Left):  x in [0.625", 8.000"], y in [0.625", 8.125"]
#   Recto (Right): x in [9.250", 16.625"], y in [0.625", 8.125"]
# ==============================================================================

def build_front_cover_inner() -> str:
    return f"""
    <div class="single-canvas">
      <img class="bg-full" src="{img_uri('cover_front.jpg')}" style="object-position: center bottom;"/>
      <div class="cover-header">
        <div class="cover-eyebrow">SHORT BIG WORDS</div>
        <h1 class="cover-title">It&rsquo;s Getting Dark</h1>
        <div class="cover-rule"></div>
        <div class="cover-author">Derek Bredensteiner</div>
      </div>
    </div>"""


def build_back_cover_inner() -> str:
    return f"""
    <div class="single-canvas back-cover-bg">
      <div class="back-cover-content">
        <div class="back-words">
          <span>imply</span> &middot; <span>intend</span> &middot; <span>assume</span> &middot; <span>clarify</span> &middot; <span>know</span>
        </div>
        <div class="back-rule"></div>
        <p class="back-quote">
          &ldquo;I ask to <strong>clarify</strong> because I don&rsquo;t <strong>assume</strong> to <strong>know</strong> if you <strong>intend</strong> to <strong>imply</strong>.&rdquo;
        </p>
        <div class="back-firefly">{firefly_mark_svg(58)}</div>
      </div>
      <div class="back-series-mark">SHORT BIG WORDS &middot; BOOK 1</div>
    </div>"""


def build_page_01_inner() -> str:
    """Page 1 (Recto): Half-title + quiet ball on three blades of grass."""
    return f"""
    <div class="single-canvas" style="background:#FAF6EE;">
      <img class="bg-full" src="{img_uri('p01_half_title_ball.jpg')}" style="object-position: center 62%;"/>
      <div class="half-title-block">
        <div class="ht-eyebrow">SHORT BIG WORDS</div>
        <div class="ht-title">It&rsquo;s Getting Dark</div>
      </div>
    </div>"""


def build_page_32_inner() -> str:
    """Page 32 (Verso): Quiet colophon mark (Zero-Sidebar Rule)."""
    return f"""
    <div class="single-canvas" style="background:#FAF6EE;">
      <div class="colophon-center">
        <div class="colophon-firefly">{firefly_mark_svg(56)}</div>
        <div class="colophon-series">SHORT BIG WORDS &middot; BOOK 1</div>
      </div>
    </div>"""


def build_spreads() -> list[tuple[str, str]]:
    """
    Returns list of 15 tuples: (spread_id, inner_html_for_17.25x8.75_canvas)
    covering Spread 1 (pp. 2-3) through Spread 15 (pp. 30-31).
    """
    spreads = []

    # --- SPREAD 1 (pp. 2–3): Dedication & Copyright (L) + Full Title Page (R) ---
    sp01 = f"""
    <div class="spread-canvas" style="background:#F7F3E8;">
      <!-- Right-half title artwork -->
      <div class="half-pane half-right">
        <img class="bg-full" src="{img_uri('p03_title_play.jpg')}" style="object-position: center bottom;"/>
      </div>
      <!-- Left page: Dedication & Copyright -->
      <div class="dedication-block">
        <p class="ded-line">For Elliott &mdash;</p>
        <p class="ded-line">who asks good questions.</p>
      </div>
      <div class="copyright-block">
        <p><strong>Short Big Words: It&rsquo;s Getting Dark</strong> &middot; Book 1</p>
        <p>Inspired by Chase Roberts&rsquo;s <em>Computer Engineering for Babies</em></p>
        <p>&copy; 2026 Derek Bredensteiner. All rights reserved.</p>
        <p>Typeset in Andika &amp; Literata &middot; First Private Edition &middot; Lincoln, Nebraska</p>
      </div>
      <!-- Right page: Title Typography -->
      <div class="title-page-header">
        <div class="tp-eyebrow">SHORT BIG WORDS</div>
        <h1 class="tp-title">It&rsquo;s Getting Dark</h1>
        <div class="tp-rule"></div>
        <div class="tp-author">Derek Bredensteiner</div>
      </div>
    </div>"""
    spreads.append(("sp01", sp01))

    # --- SPREAD 2 (pp. 4–5): Visual Rule (1 Bit Per Page) ---
    sp02 = f"""
    <div class="spread-canvas" style="background:#FAF6EE;">
      <img class="bg-full" src="{img_uri('sp02_catch.jpg')}" style="object-position: center bottom;"/>
      {speech_bubble("Catch!", "pip", 3.65, 2.35, max_w_in=2.1, tail="down-left", font_pt=23.5, highlight_core=False, align="center")}
      {thought_cloud("kit", 11.45, 0.72, w_in=3.15, h_in=2.25, icon_file="icon_ball_high_cut.png", icon_scale=0.66, trail="down-center")}
      <div class="whisper-cap" style="left:0.85in; bottom:0.55in; text-align:left;">Some things we say out loud.</div>
      <div class="whisper-cap" style="right:0.85in; bottom:0.55in; text-align:right;">Some things stay inside our heads.</div>
    </div>"""
    spreads.append(("sp02", sp02))

    # --- SPREAD 3 (pp. 6–7): The Spark ("It's getting dark.") ---
    sp03 = f"""
    <div class="spread-canvas" style="background:#ECEAE9;">
      <img class="bg-full" src="{img_uri('sp03_dark.jpg')}" style="object-position: center bottom;"/>
      {thought_cloud("pip", 1.15, 0.65, w_in=3.05, h_in=2.10, icon_file="icon_sunset_cut.png", icon_scale=0.68, trail="down-right")}
      {speech_bubble("It's getting dark.", "pip", 4.45, 2.75, max_w_in=3.35, tail="down-left", font_pt=21.5, highlight_core=False)}
      {thought_cloud("kit", 11.20, 0.85, w_in=3.20, h_in=2.30, icon_file="icon_house_door_cut.png", icon_scale=0.62, trail="down-center")}
    </div>"""
    spreads.append(("sp03", sp03))

    # --- SPREAD 4 (pp. 8–9): Agency (Split 1:1 Vignettes — Step Right -> Stop & Turn Left) ---
    sp04 = f"""
    <div class="spread-canvas" style="background:#FAF6EE;">
      <div class="half-pane half-left">
        <img class="bg-full" src="{img_uri('sp04_left_step.jpg')}" style="object-position: center bottom;"/>
      </div>
      <div class="half-pane half-right">
        <img class="bg-full" src="{img_uri('sp04_right_wait.jpg')}" style="object-position: center bottom;"/>
      </div>
      <!-- Left page: slumped step right with house cloud -->
      {thought_cloud("kit", 2.95, 0.90, w_in=2.85, h_in=2.05, icon_file="icon_house_door_cut.png", icon_scale=0.60, trail="down-center")}
      <!-- Right page: braking hard, flickering house cloud with '?' + "Wait." / "Why did you say that?" -->
      {thought_cloud("kit", 13.05, 0.65, w_in=2.45, h_in=1.75, icon_file="icon_house_door_cut.png", icon_scale=0.58, side_q=True, trail="down-left")}
      {speech_bubble("Wait.", "kit", 9.55, 1.68, max_w_in=2.0, tail="none", font_pt=22.5, highlight_core=False, align="center")}
      {speech_bubble("Why did you say that?", "kit", 9.55, 2.68, max_w_in=3.6, tail="down-right", font_pt=20.5, highlight_core=False)}
    </div>"""
    spreads.append(("sp04", sp04))

    # --- SPREAD 5 (pp. 10–11): The Q&A Loop, Part 1 ---
    sp05 = f"""
    <div class="spread-canvas" style="background:#E6EAF2;">
      <img class="bg-full" src="{img_uri('sp05_clarify.jpg')}" style="object-position: center bottom;"/>
      <!-- Pip's closed '?' thought cloud (Wellman Knowledge Access) -->
      {thought_cloud("pip", 0.85, 0.58, w_in=2.35, h_in=1.65, question_mark=True, trail="down-right")}
      <!-- Kit's house cloud with tiny '?' -->
      {thought_cloud("kit", 13.55, 0.58, w_in=2.45, h_in=1.70, icon_file="icon_house_door_cut.png", icon_scale=0.58, side_q=True, trail="down-left")}
      <!-- Page 10 dialogue (tight upper pair, clear of Pip's cap) -->
      {speech_bubble("Why do you ask?", "pip", 4.15, 0.62, max_w_in=3.55, tail="down-left", font_pt=20.5)}
      {speech_bubble("To clarify.", "kit", 5.05, 1.60, max_w_in=2.75, tail="right", font_pt=21.0)}
      <!-- Page 11 dialogue (strictly below Page 10's reply -> unmistakable Z-reading order) -->
      {speech_bubble("Why clarify?", "pip", 9.45, 2.58, max_w_in=2.90, tail="left", font_pt=20.5)}
      {speech_bubble("I don't assume to know.", "kit", 14.02, 3.52, max_w_in=2.55, tail="left", font_pt=20.2)}
    </div>"""
    spreads.append(("sp05", sp05))

    # --- SPREAD 6 (pp. 12–13): Closing the Comedic Circle (Tight Close-Up) ---
    sp06 = f"""
    <div class="spread-canvas" style="background:#DCE2EE;">
      <img class="bg-full" src="{img_uri('sp06_loop_closeup.jpg')}" style="object-position: center bottom;"/>
      <!-- Pip staring straight UP at own '?' cloud! -->
      {thought_cloud("pip", 1.15, 0.65, w_in=2.55, h_in=1.80, question_mark=True, trail="down-center")}
      <!-- Page 12 dialogue (tight upper pair) -->
      {speech_bubble("What don't you know?", "pip", 4.15, 0.68, max_w_in=3.65, tail="down-left", font_pt=20.0)}
      {speech_bubble("What you intend.", "kit", 4.72, 1.68, max_w_in=3.35, tail="right", font_pt=20.5)}
      <!-- Page 13 dialogue (strictly below Page 12's reply) + subtle loop arrow -->
      {speech_bubble("What *do* I intend?", "pip", 9.35, 2.74, max_w_in=3.55, tail="left", font_pt=20.0)}
      {speech_bubble("That's what I'm asking!", "kit", 9.35, 3.74, max_w_in=2.25, tail="right", font_pt=20.2)}
      {loop_arrow_svg(14.35, 1.65, size_in=1.18)}
    </div>"""
    spreads.append(("sp06", sp06))

    # --- SPREAD 7 (pp. 14–15): Collapsing Spiral, Pass 1 (Going Inside) ---
    sp07 = f"""
    <div class="spread-canvas" style="background:#D4DCE9;">
      <img class="bg-full" src="{img_uri('sp07_inside_ask.jpg')}" style="object-position: center bottom;"/>
      {thought_cloud("kit", 9.65, 0.72, w_in=2.95, h_in=2.08, icon_file="icon_house_door_cut.png", icon_scale=0.62, trail="down-right")}
      {speech_bubble("Help me clarify.", "kit", 4.40, 0.92, max_w_in=3.35, tail="right", font_pt=21.5)}
      {speech_bubble("Did you intend to imply it's time to go inside?", "kit", 12.75, 1.75, max_w_in=3.75, tail="down-center", font_pt=19.8)}
    </div>"""
    spreads.append(("sp07", sp07))

    # --- SPREAD 8 (pp. 16–17): Pass 1 Clears (POP! + "...Wait.") ---
    sp08 = f"""
    <div class="spread-canvas" style="background:#C8D3E5;">
      <img class="bg-full" src="{img_uri('sp08_nudge_ball.jpg')}" style="object-position: center bottom;"/>
      {speech_bubble("No! We don't have to go in yet.", "pip", 1.45, 1.05, max_w_in=3.45, tail="down-center", font_pt=20.8)}
      {pop_burst(10.85, 0.82, size_in=2.15)}
      {speech_bubble("Phew!", "kit", 13.55, 2.02, max_w_in=2.0, tail="down-left", font_pt=21.5, highlight_core=False, align="center")}
      {speech_bubble("...Wait.", "kit", 13.55, 3.10, max_w_in=2.2, tail="down-left", font_pt=21.5, highlight_core=False, align="center")}
    </div>"""
    spreads.append(("sp08", sp08))

    # --- SPREAD 9 (pp. 18–19): Collapsing Spiral, Pass 2 (Low Grass + Flashlight) ---
    sp09 = f"""
    <div class="spread-canvas" style="background:#B8C6DC;">
      <img class="bg-full" src="{img_uri('sp09_low_grass.jpg')}" style="object-position: center bottom;"/>
      <!-- Visual silence on Page 18 (Verso)! Flashlight cloud & question on Page 19 (Recto) -->
      {thought_cloud("kit", 13.05, 0.72, w_in=3.15, h_in=2.20, icon_file="icon_flashlight_cut.png", icon_scale=0.68, trail="down-center")}
      {speech_bubble("Did you intend to imply we need a flashlight?", "kit", 9.35, 1.75, max_w_in=3.60, tail="down-right", font_pt=20.0)}
    </div>"""
    spreads.append(("sp09", sp09))

    # --- SPREAD 10 (pp. 20–21): Pass 2 Clears (POP!) + Extreme Close-Up ("...at all?") ---
    sp10 = f"""
    <div class="spread-canvas" style="background:#AABBD4;">
      <div class="half-pane half-left">
        <img class="bg-full" src="{img_uri('sp10_left_scoop.jpg')}" style="object-position: center bottom;"/>
      </div>
      <div class="half-pane half-right">
        <img class="bg-full" src="{img_uri('sp10_right_closeup.jpg')}" style="object-position: center bottom;"/>
      </div>
      <!-- Page 20: Pip scoops ball cleanly + POP! -->
      {speech_bubble("No! I can still see it fine.", "pip", 0.95, 1.32, max_w_in=4.05, tail="down-center", font_pt=20.5)}
      {pop_burst(5.60, 0.85, size_in=2.05)}
      <!-- Page 21: Extreme close-up on Kit + empty '?' cloud + pivotal question (zero overlap!) -->
      {thought_cloud("kit", 13.55, 0.60, w_in=2.40, h_in=1.68, question_mark=True, trail="down-left")}
      {speech_bubble("Wait... did you intend to imply anything at all?", "kit", 9.35, 2.28, max_w_in=3.90, tail="down-right", font_pt=19.5)}
    </div>"""
    spreads.append(("sp10", sp10))

    # --- SPREAD 11 (pp. 22–23): Gate State 0 — Pure Observation + First Firefly ---
    sp11 = f"""
    <div class="spread-canvas" style="background:#566A91;">
      <img class="bg-full" src="{img_uri('sp11_high_sky.jpg')}" style="object-position: center bottom;"/>
      <!-- Repeat exact Page 6 sunset icon in Pip's cloud (proving honest Gate 0) -->
      {thought_cloud("pip", 1.10, 0.72, w_in=3.05, h_in=2.10, icon_file="icon_sunset_cut.png", icon_scale=0.68, trail="down-right", night=True)}
      {speech_bubble("No! I didn't intend to imply.", "pip", 4.35, 1.32, max_w_in=2.75, tail="down-left", font_pt=20.5, night=True)}
      {speech_bubble("I just said what I saw.", "pip", 9.45, 2.68, max_w_in=3.85, tail="left", font_pt=20.5, night=True)}
      {speech_bubble("Oh—look!", "pip", 13.05, 3.82, max_w_in=2.65, tail="none", font_pt=22.0, night=True, highlight_core=False, align="center")}
    </div>"""
    spreads.append(("sp11", sp11))

    # --- SPREAD 12 (pp. 24–25): Panoramic Firefly Wonder Climax (ZERO thought clouds!) ---
    sp12 = f"""
    <div class="spread-canvas" style="background:#253352;">
      <img class="bg-full" src="{img_uri('sp12_fireflies.jpg')}" style="object-position: center bottom;"/>
      {speech_bubble("Fireflies!", "pip", 0.90, 0.85, max_w_in=2.65, tail="none", font_pt=24.0, night=True, highlight_core=False, align="center")}
      {speech_bubble("Good thing you didn't go inside.", "pip", 0.90, 1.98, max_w_in=3.35, tail="down-center", font_pt=19.8, night=True)}
      {speech_bubble("Good thing I didn't assume.", "kit", 12.85, 3.22, max_w_in=2.55, tail="down-center", font_pt=20.0, night=True)}
    </div>"""
    spreads.append(("sp12", sp12))

    # --- SPREAD 13 (pp. 26–27): Earned Seed Sentence in Live Dialogue (5-word circuit spotlight!) ---
    sp13 = f"""
    <div class="spread-canvas" style="background:#253352;">
      <img class="bg-full" src="{img_uri('sp13_sitting_seed.jpg')}" style="object-position: center bottom;"/>
      {speech_bubble("Why do you ask?", "pip", 0.85, 0.82, max_w_in=3.30, tail="down-center", font_pt=20.0, night=True)}
      {speech_bubble("I ask to clarify", "kit", 4.35, 1.86, max_w_in=3.35, tail="down-center", font_pt=21.5, night=True, highlight_core=True)}
      {speech_bubble("because I don't assume to know if you intend to imply.", "kit", 9.55, 2.62, max_w_in=5.95, tail="left", font_pt=21.5, night=True, highlight_core=True)}
    </div>"""
    spreads.append(("sp13", sp13))

    # --- SPREAD 14 (pp. 28–29): Gate State 1 — Mirrored Setup + Wordless Klassen Grin ---
    sp14 = f"""
    <div class="spread-canvas" style="background:#253352;">
      <img class="bg-full" src="{img_uri('sp14_chilly_breeze.jpg')}" style="object-position: center bottom;"/>
      <!-- Pip's slate-blue house cloud (exact match to Spreads 3 & 7!) -->
      {thought_cloud("pip", 1.05, 0.68, w_in=3.05, h_in=2.12, icon_file="icon_house_door_cut.png", icon_scale=0.62, trail="down-right", night=True)}
      {speech_bubble("Brrr... it's getting chilly.", "pip", 4.02, 2.52, max_w_in=4.05, tail="down-left", font_pt=19.6, night=True, highlight_core=False)}
      <!-- Page 29 (Recto): 100% WORDLESS Klassen sideways grin! -->
    </div>"""
    spreads.append(("sp14", sp14))

    # --- SPREAD 15 (pp. 30–31): Boolean Flip & Warm Bedtime Close ---
    sp15 = f"""
    <div class="spread-canvas" style="background:#253352;">
      <img class="bg-full" src="{img_uri('sp15_walking_home.jpg')}" style="object-position: center bottom;"/>
      <!-- Page 30 (Verso): Kit's smiling clarification callback -->
      {speech_bubble("Just to clarify—", "kit", 1.15, 0.88, max_w_in=3.35, tail="none", font_pt=20.5, night=True)}
      {speech_bubble("Did you intend to imply it's time to go inside?", "kit", 1.15, 1.88, max_w_in=3.85, tail="right", font_pt=20.0, night=True)}
      <!-- Page 31 (Recto): Merged sage-gold cloud high above both + warm resolution -->
      {thought_cloud("merged", 11.40, 0.50, w_in=3.40, h_in=2.05, icon_file="icon_house_door_cut.png", icon_scale=0.58, trail="twin", merged=True, night=True)}
      {speech_bubble("*This* time? Yes!", "pip", 9.30, 2.55, max_w_in=2.95, tail="down-right", font_pt=20.5, night=True)}
      {speech_bubble("Now I know.", "kit", 13.55, 2.88, max_w_in=2.75, tail="down-left", font_pt=20.5, night=True)}
    </div>"""
    spreads.append(("sp15", sp15))

    return spreads


def shared_css() -> str:
    fonts_css = "".join([
        font_face_css("Andika", os.path.join(FONTS, "Andika-Regular.ttf"), weight="400", style="normal"),
        font_face_css("Andika", os.path.join(FONTS, "Andika-Bold.ttf"), weight="700", style="normal"),
        font_face_css("Andika", os.path.join(FONTS, "Andika-Italic.ttf"), weight="400", style="italic"),
        font_face_css("Literata", os.path.join(FONTS, "Literata.ttf"), weight="400 700", style="normal"),
        font_face_css("Literata", os.path.join(FONTS, "Literata-Italic.ttf"), weight="400 700", style="italic"),
        font_face_css("Lexend", os.path.join(FONTS, "Lexend.ttf"), weight="300 700", style="normal"),
    ])
    return f"""
{fonts_css}
{spread_css_base(SPEC)}
  body {{
    font-family: 'Andika', sans-serif;
    color: #141413;
    background: #FAF6EE;
  }}

  /* ===== COVERS & FRONT/BACK MATTER ===== */
  .cover-header {{
    position: absolute;
    top: 0.82in;
    left: 0.75in;
    right: 0.75in;
    text-align: center;
  }}
  .cover-eyebrow {{
    font-family: 'Lexend', 'Andika', sans-serif;
    font-size: 11.5pt;
    font-weight: 500;
    letter-spacing: 0.28em;
    color: #E7D29E;
    margin-bottom: 10pt;
  }}
  .cover-title {{
    font-family: 'Literata', Georgia, serif;
    font-size: 46pt;
    font-weight: 700;
    line-height: 1.08;
    color: #FAF6EE;
    letter-spacing: -0.01em;
  }}
  .cover-rule {{
    width: 52pt;
    height: 1.2pt;
    background: rgba(242, 193, 78, 0.62);
    margin: 15pt auto 12pt auto;
  }}
  .cover-author {{
    font-family: 'Lexend', 'Andika', sans-serif;
    font-size: 11pt;
    font-weight: 400;
    letter-spacing: 0.16em;
    color: rgba(250, 246, 238, 0.86);
  }}

  .back-cover-bg {{
    background: linear-gradient(180deg, #253352 0%, #314266 52%, #2B3958 100%);
  }}
  .back-cover-content {{
    position: absolute;
    top: 2.35in;
    left: 1.15in;
    right: 1.15in;
    text-align: center;
  }}
  .back-words {{
    font-family: 'Lexend', 'Andika', sans-serif;
    font-size: 13pt;
    letter-spacing: 0.14em;
    color: #F2C14E;
    margin-bottom: 18pt;
  }}
  .back-rule {{
    width: 64pt;
    height: 1.2pt;
    background: rgba(242, 193, 78, 0.55);
    margin: 0 auto 22pt auto;
  }}
  .back-quote {{
    font-family: 'Andika', sans-serif;
    font-size: 19pt;
    line-height: 1.55;
    color: #FAF6EE;
  }}
  .back-quote strong {{
    font-weight: 700;
    color: #F6D277;
  }}
  .back-firefly {{
    margin-top: 28pt;
  }}
  .back-series-mark {{
    position: absolute;
    bottom: 0.68in;
    left: 0.75in;
    right: 0.75in;
    text-align: center;
    font-family: 'Lexend', 'Andika', sans-serif;
    font-size: 9pt;
    letter-spacing: 0.24em;
    color: rgba(250, 246, 238, 0.65);
  }}

  /* Page 1 Half-Title */
  .half-title-block {{
    position: absolute;
    top: 1.55in;
    left: 0.85in;
    right: 0.85in;
    text-align: center;
  }}
  .ht-eyebrow {{
    font-family: 'Lexend', 'Andika', sans-serif;
    font-size: 10pt;
    letter-spacing: 0.26em;
    color: #7D7569;
    margin-bottom: 10pt;
  }}
  .ht-title {{
    font-family: 'Literata', Georgia, serif;
    font-size: 29pt;
    font-weight: 600;
    color: #232220;
  }}

  /* Spread 1 Dedication & Title */
  .dedication-block {{
    position: absolute;
    left: 1.0in;
    top: 3.25in;
    width: 6.75in;
    text-align: center;
  }}
  .ded-line {{
    font-family: 'Literata', Georgia, serif;
    font-style: italic;
    font-size: 16pt;
    line-height: 1.65;
    color: #3A352E;
  }}
  .copyright-block {{
    position: absolute;
    left: 1.0in;
    bottom: 0.78in;
    width: 6.75in;
    text-align: center;
    font-family: 'Andika', sans-serif;
    font-size: 8.5pt;
    line-height: 1.6;
    color: #7B7468;
  }}
  .title-page-header {{
    position: absolute;
    left: 9.45in;
    top: 1.15in;
    width: 7.05in;
    text-align: center;
  }}
  .tp-eyebrow {{
    font-family: 'Lexend', 'Andika', sans-serif;
    font-size: 11pt;
    letter-spacing: 0.28em;
    color: #2F5D8C;
    margin-bottom: 12pt;
  }}
  .tp-title {{
    font-family: 'Literata', Georgia, serif;
    font-size: 40pt;
    font-weight: 700;
    line-height: 1.1;
    color: #232220;
  }}
  .tp-rule {{
    width: 58pt;
    height: 1.8pt;
    background: #B85233;
    margin: 18pt auto 14pt auto;
  }}
  .tp-author {{
    font-family: 'Lexend', 'Andika', sans-serif;
    font-size: 12pt;
    letter-spacing: 0.14em;
    color: #554F46;
  }}

  /* Page 32 Colophon */
  .colophon-center {{
    position: absolute;
    top: 3.45in;
    left: 1.0in;
    right: 1.0in;
    text-align: center;
  }}
  .colophon-firefly {{
    margin-bottom: 10pt;
  }}
  .colophon-series {{
    font-family: 'Lexend', 'Andika', sans-serif;
    font-size: 9.5pt;
    letter-spacing: 0.26em;
    color: #7A7266;
  }}

  /* ===== SPEECH BUBBLES ===== */
  .bubble {{
    position: absolute;
    border-style: solid;
    border-width: 2.3pt;
    border-radius: 19pt;
    padding: 11pt 17pt 12pt 17pt;
    line-height: 1.32;
    color: #141413;
    box-shadow: 0 2pt 8pt rgba(35, 34, 32, 0.08);
    z-index: 10;
  }}
  .bubble-night {{
    box-shadow: 0 3pt 14pt rgba(12, 18, 34, 0.32);
  }}
  .b-text {{
    position: relative;
    z-index: 2;
  }}
  .sbw-word {{
    font-weight: 700;
  }}
  .bubble-pip .sbw-word {{
    color: #1F456B;
  }}
  .bubble-kit .sbw-word {{
    color: #933B21;
  }}
  .b-tail {{
    position: absolute;
    overflow: visible;
    z-index: 1;
  }}
  .b-tail-dl {{ bottom: -17.5px; left: 26px; }}
  .b-tail-dr {{ bottom: -17.5px; right: 26px; }}
  .b-tail-dc {{ bottom: -17.5px; left: 50%; margin-left: -13px; }}
  .b-tail-r  {{ right: -19px; top: 50%; margin-top: -11px; }}
  .b-tail-l  {{ left: -19px; top: 50%; margin-top: -11px; }}

  /* ===== THOUGHT CLOUDS ===== */
  .thought-cloud {{
    position: absolute;
    z-index: 8;
  }}
  .cloud-svg {{
    position: absolute;
    left: 0;
    top: 0;
    display: block;
  }}
  .cloud-inner {{
    position: absolute;
    left: 12%;
    top: 14%;
    width: 76%;
    height: 70%;
    display: flex;
    align-items: center;
    justify-content: center;
  }}
  .cloud-icon {{
    display: block;
    object-fit: contain;
  }}
  .cloud-q {{
    font-family: 'Literata', Georgia, serif;
    font-size: 54pt;
    font-weight: 700;
    line-height: 1;
    margin-top: -4pt;
  }}
  .cloud-side-q {{
    position: absolute;
    right: -4pt;
    top: 8pt;
    font-family: 'Literata', Georgia, serif;
    font-size: 30pt;
    font-weight: 700;
    line-height: 1;
  }}
  .cloud-trail {{
    position: absolute;
    overflow: visible;
  }}

  /* ===== POP! SOUND EFFECT ===== */
  .pop-burst {{
    position: absolute;
    z-index: 12;
  }}
  .pop-word {{
    position: absolute;
    left: 0;
    right: 0;
    top: 50%;
    margin-top: -16pt;
    text-align: center;
    font-family: 'Lexend', 'Andika', sans-serif;
    font-size: 24pt;
    font-weight: 700;
    letter-spacing: 0.06em;
    color: #B85233;
    transform: rotate(-8deg);
  }}

  /* ===== WHISPER CAPTIONS (Spread 2 only) ===== */
  .whisper-cap {{
    position: absolute;
    font-family: 'Literata', Georgia, serif;
    font-style: italic;
    font-size: 16pt;
    color: #534C43;
    z-index: 10;
  }}
"""


def build_reader_pdf(spreads: list[tuple[str, str]]) -> None:
    """Build trimmed screen Reader Spreads PDF (8.5"x8.5" ends + 17"x8.5" spreads)."""
    doc = build_reader_html(
        build_front_cover_inner(),
        build_page_01_inner(),
        spreads,
        build_page_32_inner(),
        build_back_cover_inner(),
        title="Short Big Words: It's Getting Dark — Reader Spreads",
        shared_css=shared_css(),
        spec=SPEC,
        spine_shadow_css=SPINE_SHADOW_COMPACT,
    )
    size = compile_pdf(doc, READER_PDF, base_url=ROOT)
    print(f"Wrote {READER_PDF} ({size / (1024*1024):.2f} MB)")


def build_lulu_interior_pdf(spreads: list[tuple[str, str]]) -> None:
    """Build 32-page 8.75"x8.75" full-bleed Lulu Press interior PDF."""
    doc = build_lulu_interior_html(
        build_page_01_inner(),
        spreads,
        build_page_32_inner(),
        title="Short Big Words: It's Getting Dark — Lulu Press 32pp Interior (8.75x8.75)",
        shared_css=shared_css(),
        spec=SPEC,
    )
    size = compile_pdf(doc, LULU_PDF, base_url=ROOT)
    print(f"Wrote {LULU_PDF} ({size / (1024*1024):.2f} MB) — 32 single pages @ 8.75x8.75in")


def build_cover_pdf() -> None:
    """Build 1-page 19.00"x10.25" Lulu Press 32-page Hardcover Casewrap Cover PDF."""
    wrap_uri = casewrap_data_uri(
        os.path.join(ILLUS, "cover_front.jpg"),
        bg_stops=((0.0, (37, 51, 82)), (0.52, (49, 66, 102)), (1.0, (43, 57, 88))),
        spec=SPEC,
        dpi=200,
        top_color=(42, 66, 104),
        bottom_color=(55, 64, 79),
        vertical_feather_px=28,
        spine_feather_px=160,
        right_mirror_px=125,
        jpeg_quality=93,
        subsampling=0,
    )
    front_html = """
      <div class="single-canvas">
        <div class="cover-header">
          <div class="cover-eyebrow">SHORT BIG WORDS</div>
          <h1 class="cover-title">It&rsquo;s Getting Dark</h1>
          <div class="cover-rule"></div>
          <div class="cover-author">Derek Bredensteiner</div>
        </div>
      </div>"""
    # Keep series mark cleanly above Lulu's bottom-right barcode safe zone (y = 7.74"–9.00").
    cover_extra_css = """
      .cw-back .back-cover-bg { background: transparent; }
      .cw-back .back-series-mark { top: 6.38in; bottom: auto; }
    """
    doc = build_casewrap_cover_html(
        build_back_cover_inner(),
        front_html,
        title="Short Big Words: It's Getting Dark — Lulu Press Hardcover Casewrap Cover (19x10.25)",
        shared_css=shared_css(),
        spec=SPEC,
        wrap_uri=wrap_uri,
        background="#253352",
        extra_css=cover_extra_css,
    )
    size = compile_pdf(doc, COVER_PDF, base_url=ROOT)
    print(f"Wrote {COVER_PDF} ({size / (1024*1024):.2f} MB) — 1-page 19x10.25in Lulu Hardcover Casewrap")


def main():
    spreads = build_spreads()
    build_reader_pdf(spreads)
    build_lulu_interior_pdf(spreads)
    build_cover_pdf()

    for report in (
        preflight_pdf(LULU_PDF, spec=SPEC, allow_low_ppi=80, allow_margin_in=0.40),
        preflight_pdf(COVER_PDF, spec=SPEC),
    ):
        print(format_preflight_summary(report))
        if not report.ok:
            raise SystemExit(1)


if __name__ == "__main__":
    main()
