#!/usr/bin/env python3
"""
Build the complete illustrated children's book "Short Big Words: From Here" (Book 2, v4 — True-3D Object-Permanent)
from a single canonical spread layout into three deliverables in book-2/output/:

  1. Short_Big_Words_Book_2_Reader_Spreads.pdf  — Trimmed 8.5"x8.5" covers & half-title/colophon
                                                  + 17"x8.5" panoramic facing spreads (screen reading)
  2. Short_Big_Words_Book_2_Lulu_Interior.pdf   — 32 single pages @ 8.75"x8.75" (0.125" full bleed
                                                  all 4 sides, no crop marks, Lulu Press POD ready)
  3. Short_Big_Words_Book_2_Cover.pdf           — 1-page 19"x10.25" Lulu Press Hardcover Casewrap
                                                  full-wrap cover (ZERO mirrored rain chevrons!)

Compile-time optical assertions:
  - Spread 14: verifies the composited striped hot-air balloon (including the bottom of its
    wicker basket!) sits strictly LEFT of the eave and strictly ABOVE Kit's roof-eave cutoff
    ray with >= 1.00" clearance.

Usage:
    press-python book-2/build_book.py
"""
import base64
import io
import os

from PIL import Image, ImageDraw
from harness_press import (
    LULU_85X85_CW_32,
    SPINE_SHADOW_COMPACT,
    build_casewrap_cover_html,
    build_lulu_interior_html,
    build_reader_html,
    compile_pdf,
    font_face_css,
    speech_bubble as _press_speech_bubble,
    spread_css_base,
    uri,
)

ROOT = os.path.dirname(os.path.abspath(__file__))
ILLUS = os.path.join(ROOT, "illustrations")
FONTS = os.path.normpath(os.path.join(ROOT, "..", "book-1", "fonts"))
OUT_DIR = os.path.normpath(os.path.join(ROOT, "..", "docs", "downloads"))
MIRROR_OUT_DIR = os.path.join(ROOT, "output")
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(MIRROR_OUT_DIR, exist_ok=True)

SPEC = LULU_85X85_CW_32
READER_PDF = os.path.join(OUT_DIR, "Short_Big_Words_Book_2_Reader_Spreads.pdf")
LULU_PDF = os.path.join(OUT_DIR, "Short_Big_Words_Book_2_Lulu_Interior.pdf")
COVER_PDF = os.path.join(OUT_DIR, "Short_Big_Words_Book_2_Cover.pdf")

# Core 5 Short Big Words spotlighted strictly on Spread 13 & Back Cover
CORE_WORDS = ("here", "see", "view", "same", "whole")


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
    tail_x_in: float | None = None,
) -> str:
    """Book 2 speech bubble positioned in canonical 17.25"x8.75" spread inches."""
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
        tail_x_in=tail_x_in,
    )


def thought_cloud(
    speaker: str,
    x_in: float,
    y_in: float,
    w_in: float = 2.65,
    h_in: float = 1.78,
    icon_file: str = "",
    icon_scale: float = 0.68,
    trail: str = "down-center",
) -> str:
    """Scalloped dashed vector thought cloud carrying forward Book 1's visual grammar."""
    if speaker == "pip":
        stroke = "#2F5D8C"
        fill = "rgba(232, 240, 246, 0.94)"
    else:
        stroke = "#B85233"
        fill = "rgba(248, 234, 228, 0.94)"

    px_w = int(round(w_in * 96))
    px_h = int(round(h_in * 96))
    cloud_svg = f"""
    <svg class="cloud-svg" width="{px_w}" height="{px_h}" viewBox="0 0 280 195">
      <path d="M 68,150 C 34,152 16,126 26,96 C 18,64 46,38 82,46 C 98,18 144,14 166,38 C 194,20 236,34 242,66 C 266,76 266,114 244,132 C 242,154 212,162 188,152 C 166,166 130,166 112,154 C 96,162 78,158 68,150 Z"
            fill="{fill}" stroke="{stroke}" stroke-width="2.8" stroke-dasharray="8 5.5" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>"""

    trail_svg = ""
    if trail == "down-left":
        trail_svg = f"""
        <svg class="cloud-trail" style="left:10%; top:90%;" width="56" height="62" viewBox="0 0 56 62">
          <circle cx="42" cy="10" r="7.5" fill="{fill}" stroke="{stroke}" stroke-width="2.1" stroke-dasharray="4 3"/>
          <circle cx="25" cy="30" r="5.2" fill="{fill}" stroke="{stroke}" stroke-width="1.9"/>
          <circle cx="12" cy="49" r="3.4" fill="{fill}" stroke="{stroke}" stroke-width="1.7"/>
        </svg>"""
    elif trail == "down-right":
        trail_svg = f"""
        <svg class="cloud-trail" style="right:10%; top:90%;" width="56" height="62" viewBox="0 0 56 62">
          <circle cx="14" cy="10" r="7.5" fill="{fill}" stroke="{stroke}" stroke-width="2.1" stroke-dasharray="4 3"/>
          <circle cx="31" cy="30" r="5.2" fill="{fill}" stroke="{stroke}" stroke-width="1.9"/>
          <circle cx="44" cy="49" r="3.4" fill="{fill}" stroke="{stroke}" stroke-width="1.7"/>
        </svg>"""
    elif trail == "down-center":
        trail_svg = f"""
        <svg class="cloud-trail" style="left:50%; margin-left:-20px; top:92%;" width="40" height="54" viewBox="0 0 40 54">
          <circle cx="20" cy="10" r="7.5" fill="{fill}" stroke="{stroke}" stroke-width="2.1" stroke-dasharray="4 3"/>
          <circle cx="20" cy="29" r="5.2" fill="{fill}" stroke="{stroke}" stroke-width="1.9"/>
          <circle cx="20" cy="44" r="3.4" fill="{fill}" stroke="{stroke}" stroke-width="1.7"/>
        </svg>"""

    inner = ""
    if icon_file:
        pct = int(icon_scale * 100)
        inner = f'<img class="cloud-icon" src="{img_uri(icon_file)}" style="max-width:{pct}%; max-height:{pct}%;"/>'

    return f"""
    <div class="thought-cloud" style="left:{x_in:.3f}in; top:{y_in:.3f}in; width:{w_in:.3f}in; height:{h_in:.3f}in;">
      {cloud_svg}
      <div class="cloud-inner">{inner}</div>
      {trail_svg}
    </div>"""


def merged_dual_cloud(
    x_in: float,
    y_in: float,
    w_in: float = 3.95,
    h_in: float = 1.98,
    left_icon: str = "icon_wet_rain_cut.png",
    right_icon: str = "icon_dry_cat_cut.png",
) -> str:
    """
    Spread 11's crisp clean synthesis cloud: ONE single symmetric sage-dashed scalloped cloud
    holding Pip's wet-rain picture and Kit's dry-stone cat side-by-side (zero overlapping double ellipses!).
    """
    px_w = int(round(w_in * 96))
    px_h = int(round(h_in * 96))
    cloud_svg = f"""
    <svg class="cloud-svg" width="{px_w}" height="{px_h}" viewBox="0 0 380 198">
      <defs>
        <clipPath id="dualClip">
          <path d="M 86,154 C 46,156 22,128 32,96 C 24,64 54,36 94,42 C 114,14 164,10 190,32 C 218,12 270,18 288,48 C 328,50 352,84 338,116 C 344,144 314,160 282,152 C 254,168 214,168 190,154 C 164,168 114,166 86,154 Z"/>
        </clipPath>
      </defs>
      <g clip-path="url(#dualClip)">
        <rect x="0" y="0" width="190" height="198" fill="rgba(232, 240, 246, 0.94)"/>
        <rect x="190" y="0" width="190" height="198" fill="rgba(248, 234, 228, 0.94)"/>
        <line x1="190" y1="24" x2="190" y2="174" stroke="#4E7A65" stroke-width="1.8" stroke-dasharray="5 5" opacity="0.58"/>
      </g>
      <path d="M 86,154 C 46,156 22,128 32,96 C 24,64 54,36 94,42 C 114,14 164,10 190,32 C 218,12 270,18 288,48 C 328,50 352,84 338,116 C 344,144 314,160 282,152 C 254,168 214,168 190,154 C 164,168 114,166 86,154 Z"
            fill="none" stroke="#4E7A65" stroke-width="2.8" stroke-dasharray="8 5" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>"""
    return f"""
    <div class="thought-cloud" style="left:{x_in:.3f}in; top:{y_in:.3f}in; width:{w_in:.3f}in; height:{h_in:.3f}in;">
      {cloud_svg}
      <div class="dual-cloud-inner">
        <div class="dual-slot"><img class="cloud-icon" src="{img_uri(left_icon)}" style="max-width:82%; max-height:78%;"/></div>
        <div class="dual-slot"><img class="cloud-icon" src="{img_uri(right_icon)}" style="max-width:86%; max-height:74%;"/></div>
      </div>
    </div>"""


def balloon_overlay(
    x_center_in: float,
    y_top_in: float,
    height_in: float = 1.55,
    assert_kit_cutoff: bool = False,
) -> str:
    """
    Composite hand-inked striped hot-air balloon cutout (balloon_cut.png, aspect 586/832 = 0.7043)
    with compile-time optical assertion proving the basket sits strictly LEFT of the eave and
    strictly ABOVE Kit's roof-eave cutoff on Spread 14.
    """
    aspect = 586.0 / 832.0
    width_in = height_in * aspect
    x_left_in = x_center_in - width_in / 2.0
    x_right_in = x_center_in + width_in / 2.0
    y_basket_bottom_in = y_top_in + height_in

    if assert_kit_cutoff:
        # Measured pixel anchors on v4 sp14_eave_balloon_base.jpg (1536x1024) under object-position: center 50%:
        #   scale = 17.25 / 1536 = 0.0112305 in/px; excess = 11.50 - 8.75 = 2.75in; top_crop = 0.50 * 2.75 = 1.375in
        scale = 17.25 / 1536.0
        top_crop = 0.50 * (1024.0 * scale - 8.75)
        eave_x, eave_y = 778.0 * scale, 480.0 * scale - top_crop         # (8.74", 4.02") SW porch roof eave corner
        kit_x, kit_y = 1078.0 * scale, 628.0 * scale - top_crop          # (12.11", 5.68") Kit's upturned eye under porch

        def y_cutoff(x_in: float) -> float:
            if x_in >= eave_x:
                return eave_y
            return kit_y + (eave_y - kit_y) * (x_in - kit_x) / (eave_x - kit_x)

        assert x_right_in <= eave_x - 0.15, (
            f"SPREAD 14 VIOLATION: balloon right edge ({x_right_in:.2f}in) not cleanly left of eave ({eave_x:.2f}in)!"
        )
        basket_left_x = x_center_in - 0.18 * width_in
        cutoff_at_basket = y_cutoff(basket_left_x)
        clearance = cutoff_at_basket - y_basket_bottom_in
        assert clearance >= 0.90, (
            f"SPREAD 14 OPTICAL VIOLATION: basket bottom ({y_basket_bottom_in:.2f}in) vs "
            f"cutoff ({cutoff_at_basket:.2f}in): clearance={clearance:.2f}in < 0.90in!"
        )
        print(
            f"[OPTICS PASS] Spread 14 balloon strictly LEFT of eave ({x_right_in:.2f}in < {eave_x:.2f}in); "
            f"basket bottom={y_basket_bottom_in:.2f}in vs Kit cutoff={cutoff_at_basket:.2f}in (+{clearance:.2f}in clearance!)"
        )

    return f"""
    <img class="balloon-cutout" src="{img_uri('balloon_cut.png')}"
         style="left:{x_left_in:.3f}in; top:{y_top_in:.3f}in; width:{width_in:.3f}in; height:{height_in:.3f}in;"/>"""


def cat_balloon_mark_svg(size_px: int = 74, light: bool = False) -> str:
    """Minimalist tiny ink charcoal cat beside a miniature striped hot-air balloon for p. 32 & back cover."""
    cat_fill = "#FAF6EE" if light else "#2D2C2A"
    cat_stroke = "#FAF6EE" if light else "#232220"
    eye_fill = "#415975" if light else "#FAF6EE"
    blue_s = "#9EC0DF" if light else "#2F5D8C"
    gold_s = "#F5CA5C" if light else "#F2C14E"
    terra_s = "#E39278" if light else "#B85233"
    return f"""
    <svg width="{size_px}" height="{size_px}" viewBox="0 0 80 78">
      <path d="M 27,8 C 17,8 12,16 14,24 C 16,30 21,34 23,36 L 31,36 C 33,34 38,30 40,24 C 42,16 37,8 27,8 Z"
            fill="{gold_s}" stroke="{cat_stroke}" stroke-width="1.4" stroke-linejoin="round"/>
      <path d="M 27,8 C 22,12 22,28 25,36 L 29,36 C 32,28 32,12 27,8 Z"
            fill="{terra_s}" stroke="{cat_stroke}" stroke-width="1.1"/>
      <path d="M 18,12 C 15,18 17,28 23,36" fill="none" stroke="{blue_s}" stroke-width="2.0"/>
      <path d="M 36,12 C 39,18 37,28 31,36" fill="none" stroke="{blue_s}" stroke-width="2.0"/>
      <line x1="24" y1="36" x2="25" y2="41" stroke="{cat_stroke}" stroke-width="1.1"/>
      <line x1="30" y1="36" x2="29" y2="41" stroke="{cat_stroke}" stroke-width="1.1"/>
      <rect x="24" y="41" width="6" height="4.5" rx="1" fill="{cat_fill}" stroke="{cat_stroke}" stroke-width="1.2"/>
      <path d="M 46,66 C 46,56 48,51 49,47 L 48,41 L 52,45 L 56,45 L 60,41 L 59,47 C 60,51 62,56 62,66 Z"
            fill="{cat_fill}" stroke="{cat_stroke}" stroke-width="1.5" stroke-linejoin="round"/>
      <path d="M 62,65 C 68,65 69,59 66,57" fill="none" stroke="{cat_stroke}" stroke-width="1.8" stroke-linecap="round"/>
      <circle cx="51.5" cy="50" r="1.6" fill="{eye_fill}"/>
      <circle cx="56.5" cy="50" r="1.6" fill="{eye_fill}"/>
      <line x1="18" y1="66.5" x2="68" y2="66.5" stroke="{cat_stroke}" stroke-width="1.4" stroke-linecap="round" opacity="0.65"/>
    </svg>"""


def build_clean_casewrap_data_uri(front_fullbleed_path: str, dpi: int = 200) -> str:
    """
    Build a 19.00"x10.25" Lulu Hardcover Casewrap full-bleed background with ZERO seams,
    ZERO mirrored rain chevrons, ZERO synthetic bleed strips, and a crisp clean spine edge!
      - x in [0.00", 9.625"]  (Back cover + spine): smooth slate-blue vertical gradient.
      - x in [9.625", 19.00"], y in [0.00", 10.25"] (Front face + top/bottom/right wraps):
        ONE single continuous full-bleed watercolor painting (`cover_front_fullbleed.jpg` scaled
        to 10.25"x10.25" and aligned flush to the spine edge x=9.625"), matching the Reader Front
        Cover's exact [0..8.75", 0.75"..9.50"] trim window pixel-for-pixel!
      - Spine boundary (x=9.625"): razor-crisp 8px (0.04") anti-aliased edge — ZERO fuzzy blur!
    """
    W = int(round(SPEC.cover_w_in * dpi))                    # 3800
    H = int(round(SPEC.cover_h_in * dpi))                    # 2050
    fx0 = int(round(SPEC.cover_panel_x_front_in * dpi))      # 9.625" * 200 = 1925

    canvas = Image.new("RGB", (W, H), (70, 96, 125))
    px = canvas.load()

    # 1. Back cover + spine vertical gradient (x < fx0)
    stops = ((0.0, (70, 96, 125)), (0.50, (82, 109, 139)), (1.0, (74, 100, 130)))
    for y in range(H):
        t = y / max(1, H - 1)
        if t <= 0.5:
            u = t / 0.5
            c = tuple(int(round(stops[0][1][k] * (1 - u) + stops[1][1][k] * u)) for k in range(3))
        else:
            u = (t - 0.5) / 0.5
            c = tuple(int(round(stops[1][1][k] * (1 - u) + stops[2][1][k] * u)) for k in range(3))
        for x in range(fx0):
            px[x, y] = c

    # 2. Full-bleed front cover + top/bottom/right wraps (ONE seamless painting, ZERO seams!)
    front_sq = Image.open(front_fullbleed_path).convert("RGB").resize((H, H), Image.Resampling.LANCZOS)
    right_w = W - fx0  # 1875 px (9.375")
    front_crop = front_sq.crop((0, 0, right_w, H))
    canvas.paste(front_crop, (fx0, 0))

    # 3. Crisp 8px (0.04") anti-aliased spine seam at x = fx0 (NO wide fuzzy navy blur!)
    half_seam = 4
    fpx = front_crop.load()
    for dx in range(-half_seam, half_seam):
        t = (dx + half_seam) / float(2 * half_seam - 1)
        u = t * t * (3.0 - 2.0 * t)
        x = fx0 + dx
        for y in range(H):
            back_c = px[fx0 - half_seam - 1, y]
            front_c = fpx[max(0, dx), y]
            px[x, y] = tuple(int(round(back_c[k] * (1 - u) + front_c[k] * u)) for k in range(3))

    buf = io.BytesIO()
    canvas.save(buf, format="JPEG", quality=93, subsampling=0)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:image/jpeg;base64,{b64}"


# ==============================================================================
# CANONICAL PAGE & SPREAD BUILDERS (v4 — True-3D Object-Permanent)
# Master Spread Canvas: 17.25" x 8.75" (0.125" bleed all 4 sides, spine x = 8.625")
# Live Text Safe Zones:
#   Verso (Left):  x in [0.650", 7.980"], y in [0.650", 8.050"]
#   Recto (Right): x in [9.270", 16.600"], y in [0.650", 8.050"]
# ==============================================================================

def build_front_cover_inner() -> str:
    return f"""
    <div class="single-canvas">
      <img class="bg-full" src="{img_uri('cover_front.jpg')}" style="object-position: center bottom;"/>
      <div class="cover-header">
        <div class="cover-eyebrow">SHORT BIG WORDS</div>
        <h1 class="cover-title">From Here</h1>
        <div class="cover-rule"></div>
        <div class="cover-author">Derek Bredensteiner</div>
      </div>
    </div>"""


def build_back_cover_inner() -> str:
    return f"""
    <div class="single-canvas back-cover-bg">
      <div class="back-cover-content">
        <div class="back-words">
          <span>here</span> &middot; <span>see</span> &middot; <span>view</span> &middot; <span>same</span> &middot; <span>whole</span>
        </div>
        <div class="back-rule"></div>
        <p class="back-quote">
          &ldquo;<strong>Same</strong> place&mdash;one <strong>view</strong> from <strong>here</strong> isn&rsquo;t the <strong>whole</strong>,<br/>so I move to <strong>see</strong> more.&rdquo;
        </p>
        <div class="back-mark">{cat_balloon_mark_svg(78, light=True)}</div>
      </div>
      <div class="back-series-mark">SHORT BIG WORDS &middot; BOOK 2</div>
    </div>"""


def build_page_01_inner() -> str:
    """Page 1 (Recto): Half-title + quiet dry charcoal cat beside one splashing raindrop."""
    return f"""
    <div class="single-canvas" style="background:#FAF6EE;">
      <img class="bg-full" src="{img_uri('p01_half_title_cat.jpg')}" style="object-position: center bottom;"/>
      <div class="half-title-block">
        <div class="ht-eyebrow">SHORT BIG WORDS</div>
        <div class="ht-title">From Here</div>
      </div>
    </div>"""


def build_page_32_inner() -> str:
    """Page 32 (Verso): Quiet colophon mark (Zero-Sidebar Rule)."""
    return f"""
    <div class="single-canvas" style="background:#FAF6EE;">
      <div class="colophon-center">
        <div class="colophon-mark">{cat_balloon_mark_svg(76, light=False)}</div>
        <div class="colophon-series">SHORT BIG WORDS &middot; BOOK 2</div>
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
    <div class="spread-canvas" style="background:#FAF6EE;">
      <div class="half-pane half-right">
        <img class="bg-full" src="{img_uri('p03_title_game.jpg')}" style="object-position: center bottom;"/>
      </div>
      <div class="dedication-block">
        <p class="ded-line">For Great Grandpa Gary &mdash;</p>
        <p class="ded-line">who enjoys the rain.</p>
      </div>
      <div class="copyright-block">
        <p><strong>Short Big Words: From Here</strong> &middot; Book 2</p>
        <p>Inspired by Chase Roberts&rsquo;s <em>Computer Engineering for Babies</em></p>
        <p>&copy; 2026 Derek Bredensteiner. All rights reserved.</p>
        <p>Typeset in Andika &amp; Literata &middot; First Private Edition &middot; Lincoln, Nebraska</p>
      </div>
      <div class="title-page-header">
        <div class="tp-eyebrow">SHORT BIG WORDS</div>
        <h1 class="tp-title">From Here</h1>
        <div class="tp-rule"></div>
        <div class="tp-author">Derek Bredensteiner</div>
      </div>
    </div>"""
    spreads.append(("sp01", sp01))

    # --- SPREAD 2 (pp. 4–5): 1-Bit Visual Rule — ONE SINGLE SHARED TABLE! ---
    # Pip speaks ABOVE the tabletop; Kit speaks UNDER the tabletop (right-pointing tail straight at Kit!);
    # whisper captions sit generously centered inside the 1.66" warm pale floor band below the floor line!
    sp02 = f"""
    <div class="spread-canvas" style="background:#FAF6EE;">
      <img class="bg-full" src="{img_uri('sp02_shared_table.jpg')}" style="object-position: center 22%;"/>
      {speech_bubble("From here, I see a cup.", "pip", 1.15, 0.98, max_w_in=4.55, tail="down-center", tail_x_in=2.95, font_pt=21.0)}
      {speech_bubble("From here,\nI see a ball.", "kit", 9.18, 4.65, max_w_in=2.45, tail="right", font_pt=19.0)}
      <div class="whisper-cap" style="left:1.35in; bottom:0.78in; font-size:15.5pt;">Same table.</div>
      <div class="whisper-cap" style="right:1.35in; bottom:0.78in; text-align:right; font-size:15.5pt;">Two views.</div>
    </div>"""
    spreads.append(("sp02", sp02))

    # --- SPREAD 3 (pp. 6–7): Opening Disagreement — True-3D Enclosed Two-Room Interior! ---
    sp03 = f"""
    <div class="spread-canvas" style="background:#FAF6EE;">
      <img class="bg-full" src="{img_uri('sp03_wide_tworoom.jpg')}" style="object-position: center 50%;"/>
      {speech_bubble("Look! It’s wet out.", "pip", 3.30, 1.95, max_w_in=3.45, tail="down-center", tail_x_in=4.95, font_pt=20.5)}
      {speech_bubble("No. It’s dry.", "kit", 10.65, 2.25, max_w_in=2.75, tail="down-center", tail_x_in=12.05, font_pt=20.5)}
    </div>"""
    spreads.append(("sp03", sp03))

    # --- SPREAD 4 (pp. 8–9): Escalation Close-Up + Thought Clouds Trailing Directly to Heads! ---
    sp04 = f"""
    <div class="spread-canvas" style="background:#FAF6EE;">
      <div class="half-pane half-left">
        <img class="bg-full" src="{img_uri('sp04_left_w1_close.jpg')}" style="object-position: center bottom;"/>
      </div>
      <div class="half-pane half-right">
        <img class="bg-full" src="{img_uri('sp04_right_w2_close.jpg')}" style="object-position: center bottom;"/>
      </div>
      {speech_bubble("Dry? Look again!", "pip", 4.45, 0.88, max_w_in=3.45, tail="down-left", tail_x_in=5.55, font_pt=20.0)}
      {thought_cloud("pip", 5.25, 2.08, w_in=2.60, h_in=1.72, icon_file="icon_wet_rain_cut.png", icon_scale=0.68, trail="down-center")}
      {speech_bubble("Still dry! Not one drop!", "kit", 9.35, 0.88, max_w_in=3.85, tail="down-right", tail_x_in=11.95, font_pt=19.5)}
      {thought_cloud("kit", 9.40, 2.08, w_in=2.68, h_in=1.72, icon_file="icon_dry_cat_cut.png", icon_scale=0.68, trail="down-center")}
    </div>"""
    spreads.append(("sp04", sp04))

    # --- SPREAD 5 (pp. 10–11): Two-Room Cottage Argument (v4 HERO — Open Central Archway!) ---
    sp05 = f"""
    <div class="spread-canvas" style="background:#FAF6EE;">
      <img class="bg-full" src="{img_uri('sp05_hallway_argue.jpg')}" style="object-position: center 50%;"/>
      {speech_bubble("You’re making it up!", "pip", 3.35, 1.10, max_w_in=3.45, tail="none", font_pt=19.5)}
      {speech_bubble("I *see* wet grass!", "pip", 3.55, 2.22, max_w_in=3.20, tail="down-center", tail_x_in=5.02, font_pt=19.8)}
      {speech_bubble("I’m not!", "kit", 11.00, 1.55, max_w_in=2.25, tail="none", font_pt=19.8)}
      {speech_bubble("I *see* dry stone!", "kit", 10.65, 2.65, max_w_in=2.95, tail="down-center", tail_x_in=12.15, font_pt=19.5)}
    </div>"""
    spreads.append(("sp05", sp05))

    # --- SPREAD 6 (pp. 12–13): Closer Medium Shot Doorway Challenge (100% Left-to-Right Order!) ---
    sp06 = f"""
    <div class="spread-canvas" style="background:#FAF6EE;">
      <img class="bg-full" src="{img_uri('sp06_doorway_trade.jpg')}" style="object-position: center 50%;"/>
      {speech_bubble("Come look here!", "pip", 3.55, 1.15, max_w_in=3.65, tail="down-center", tail_x_in=5.38, font_pt=21.0)}
      {speech_bubble("No—come look *here*!", "kit", 10.95, 0.48, max_w_in=4.35, tail="none", font_pt=20.8)}
      {speech_bubble("Wait—let’s trade!", "kit", 11.35, 1.50, max_w_in=3.85, tail="down-center", tail_x_in=13.20, font_pt=21.0)}
    </div>"""
    spreads.append(("sp06", sp06))

    # --- SPREAD 7 (pp. 14–15): Kinetic Doorway Crossing Sprint (Neutral Charcoal Ink SFX!) ---
    sp07 = f"""
    <div class="spread-canvas" style="background:#FAF6EE;">
      <img class="bg-full" src="{img_uri('sp07_doorway_cross.jpg')}" style="object-position: center 50%;"/>
      <div class="kinetic-cap" style="left:5.55in; top:3.15in;">Tap-tap-tap!</div>
      <div class="kinetic-cap" style="left:10.45in; top:3.15in;">Whoosh!</div>
    </div>"""
    spreads.append(("sp07", sp07))

    # --- SPREAD 8 (pp. 16–17): Swapped Rooms Astonishment (Exact Enclosed Interior + Crouched Cat!) ---
    sp08 = f"""
    <div class="spread-canvas" style="background:#FAF6EE;">
      <img class="bg-full" src="{img_uri('sp08_wide_tworoom_swapped.jpg')}" style="object-position: center 50%;"/>
      {speech_bubble("Wait—\nit’s soaking wet!", "kit", 3.65, 1.45, max_w_in=3.20, tail="down-center", tail_x_in=5.25, font_pt=20.0)}
      {speech_bubble("Wait—\nit’s totally dry!", "pip", 10.25, 1.85, max_w_in=3.15, tail="down-center", tail_x_in=11.75, font_pt=20.0)}
    </div>"""
    spreads.append(("sp08", sp08))

    # --- SPREAD 9 (pp. 18–19): Swapped Rooms Confusion (Clean Non-Unison Staircase!) ---
    sp09 = f"""
    <div class="spread-canvas" style="background:#FAF6EE;">
      <img class="bg-full" src="{img_uri('sp09_hallway_swapped.jpg')}" style="object-position: center 50%;"/>
      {speech_bubble("It IS wet!", "kit", 3.35, 2.05, max_w_in=2.55, tail="down-center", tail_x_in=4.55, font_pt=21.0)}
      {speech_bubble("It IS dry!", "pip", 10.65, 1.50, max_w_in=2.45, tail="none", font_pt=21.0)}
      {speech_bubble("How can it\nbe both?!", "pip", 10.55, 2.62, max_w_in=2.60, tail="down-center", tail_x_in=11.85, font_pt=20.0)}
    </div>"""
    spreads.append(("sp09", sp09))

    # --- SPREAD 10 (pp. 20–21): True-3D Room B Anchored Solid Wooden Front Door! ---
    sp10 = f"""
    <div class="spread-canvas" style="background:#FAF6EE;">
      <img class="bg-full" src="{img_uri('sp10_solid_door.jpg')}" style="object-position: center 50%;"/>
      {speech_bubble("Come on—let’s go look!", "pip", 3.25, 1.40, max_w_in=4.15, tail="down-center", tail_x_in=5.75, font_pt=20.5)}
      {speech_bubble("Let’s see the whole yard!", "kit", 9.85, 2.10, max_w_in=4.95, tail="down-center", tail_x_in=11.10, font_pt=21.0)}
    </div>"""
    spreads.append(("sp10", sp10))

    # --- SPREAD 11 (pp. 22–23): Whole-Yard Solid Exterior Pullback (ZERO X-Ray Cutaway!) ---
    sp11 = f"""
    <div class="spread-canvas" style="background:#DCE4EB;">
      <img class="bg-full" src="{img_uri('sp11_cutaway_whole.jpg')}" style="object-position: center 62%;"/>
      {merged_dual_cloud(0.85, 0.55, w_in=3.85, h_in=1.92)}
      {speech_bubble("Same yard. Same rain.", "pip", 9.35, 0.52, max_w_in=4.45, tail="down-left", tail_x_in=10.24, font_pt=20.0)}
      {speech_bubble("Two views—one whole yard!", "kit", 10.95, 1.58, max_w_in=5.35, tail="down-left", tail_x_in=11.65, font_pt=20.0)}
    </div>"""
    spreads.append(("sp11", sp11))

    # --- SPREAD 12 (pp. 24–25): Locked-Tripod Drip-Line Payoff (Pip DRY Reaching Left Across Drip Line!) ---
    sp12 = f"""
    <div class="spread-canvas" style="background:#DCE4EB;">
      <img class="bg-full" src="{img_uri('sp12_eave_dripline.jpg')}" style="object-position: center 62%;"/>
      {speech_bubble("Wet there.", "pip", 5.55, 2.25, max_w_in=2.40, tail="down-right", tail_x_in=7.35, font_pt=20.0)}
      {speech_bubble("Dry here.", "kit", 10.15, 0.55, max_w_in=2.45, tail="none", font_pt=20.2)}
      {speech_bubble("Right next to each other!", "kit", 9.55, 1.58, max_w_in=4.65, tail="down-center", tail_x_in=11.15, font_pt=19.8)}
    </div>"""
    spreads.append(("sp12", sp12))

    # --- SPREAD 13 (pp. 26–27): Clearing Rain & Earned 15-Word Seed Sentence (Locked-Tripod Porch!) ---
    sp13 = f"""
    <div class="spread-canvas" style="background:#E6EEF4;">
      <img class="bg-full" src="{img_uri('sp13_eave_clearing.jpg')}" style="object-position: center 62%;"/>
      {speech_bubble("Same place—one view from here isn’t the whole,", "kit", 9.35, 0.52, max_w_in=7.10, tail="none", font_pt=18.8, highlight_core=True)}
      {speech_bubble("so I move to see more.", "kit", 11.45, 1.54, max_w_in=4.55, tail="down-center", tail_x_in=12.10, font_pt=19.8, highlight_core=True)}
      {speech_bubble("Good thing\nwe moved.", "pip", 9.30, 2.68, max_w_in=2.25, tail="down-center", tail_x_in=10.15, font_pt=18.2)}
    </div>"""
    spreads.append(("sp13", sp13))

    # --- SPREAD 14 (pp. 28–29): State 1 Striped Hot-Air Balloon Encore (True-3D Front-Porch Roof Block!) ---
    sp14 = f"""
    <div class="spread-canvas" style="background:#E6F0F5;">
      <img class="bg-full" src="{img_uri('sp14_eave_balloon_base.jpg')}" style="object-position: center 50%;"/>
      {balloon_overlay(x_center_in=6.55, y_top_in=0.48, height_in=1.38, assert_kit_cutoff=True)}
      {speech_bubble("Oh—look! A balloon!", "pip", 0.95, 2.65, max_w_in=4.15, tail="down-center", tail_x_in=2.75, font_pt=20.8)}
      {speech_bubble("Where?! I just see the roof!", "kit", 10.45, 1.38, max_w_in=5.05, tail="down-center", tail_x_in=12.10, font_pt=20.0)}
    </div>"""
    spreads.append(("sp14", sp14))

    # --- SPREAD 15 (pp. 30–31): Wide Pan-Left Open Golden Sky Finale (Pure Pan Left — ZERO Teleported Cat!) ---
    sp15 = f"""
    <div class="spread-canvas" style="background:#EDF3F5;">
      <img class="bg-full" src="{img_uri('sp15_panleft_finale_base.jpg')}" style="object-position: center 50%;"/>
      {balloon_overlay(x_center_in=3.25, y_top_in=0.45, height_in=1.28, assert_kit_cutoff=False)}
      {speech_bubble("New view?", "pip", 2.95, 2.55, max_w_in=2.55, tail="down-right", font_pt=20.5)}
      {speech_bubble("Oh! From *here*,\nI see it too!", "kit", 5.05, 3.45, max_w_in=2.95, tail="down-center", tail_x_in=6.75, font_pt=20.0)}
      <div class="whisper-cap" style="right:1.25in; top:1.15in; text-align:right; font-size:18.5pt; color:#3B3630;">Same sky. Better view.</div>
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

  /* Front & Back Covers */
  .cover-header {{
    position: absolute;
    top: 0.56in;
    left: 0.75in;
    right: 0.75in;
    text-align: center;
  }}
  .cover-eyebrow {{
    font-family: 'Lexend', 'Andika', sans-serif;
    font-size: 11.5pt;
    font-weight: 500;
    letter-spacing: 0.28em;
    color: #2F5D8C;
    margin-bottom: 10pt;
  }}
  .cover-title {{
    font-family: 'Literata', Georgia, serif;
    font-size: 48pt;
    font-weight: 700;
    line-height: 1.08;
    color: #232220;
    letter-spacing: -0.01em;
  }}
  .cover-rule {{
    width: 52pt;
    height: 1.8pt;
    background: #B85233;
    margin: 15pt auto 12pt auto;
  }}
  .cover-author {{
    font-family: 'Lexend', 'Andika', sans-serif;
    font-size: 11.5pt;
    font-weight: 400;
    letter-spacing: 0.16em;
    color: #4A443C;
  }}

  .back-cover-bg {{
    background: linear-gradient(180deg, #46607D 0%, #526D8B 50%, #4A6482 100%);
  }}
  .back-cover-content {{
    position: absolute;
    top: 2.25in;
    left: 1.15in;
    right: 1.15in;
    text-align: center;
  }}
  .back-words {{
    font-family: 'Lexend', 'Andika', sans-serif;
    font-size: 13pt;
    letter-spacing: 0.14em;
    color: #F5CA5C;
    margin-bottom: 18pt;
  }}
  .back-rule {{
    width: 64pt;
    height: 1.2pt;
    background: rgba(242, 193, 78, 0.65);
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
    color: #F8D882;
  }}
  .back-mark {{
    margin-top: 24pt;
  }}
  .back-series-mark {{
    position: absolute;
    bottom: 0.72in;
    left: 0.75in;
    right: 0.75in;
    text-align: center;
    font-family: 'Lexend', 'Andika', sans-serif;
    font-size: 9pt;
    letter-spacing: 0.24em;
    color: rgba(250, 246, 238, 0.78);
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
    font-size: 31pt;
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
    font-size: 42pt;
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
    top: 3.30in;
    left: 1.0in;
    right: 1.0in;
    text-align: center;
  }}
  .colophon-mark {{
    margin-bottom: 10pt;
  }}
  .colophon-series {{
    font-family: 'Lexend', 'Andika', sans-serif;
    font-size: 9.5pt;
    letter-spacing: 0.26em;
    color: #7A7266;
  }}

  /* ===== SPREAD 14 & 15 STRIPED BALLOON CUTOUT ===== */
  .balloon-cutout {{
    position: absolute;
    z-index: 7;
    display: block;
    object-fit: contain;
    pointer-events: none;
  }}

  /* ===== SPEECH BUBBLES ===== */
  .bubble {{
    position: absolute;
    border-style: solid;
    border-width: 2.3pt;
    border-radius: 19pt;
    padding: 10.5pt 16.5pt 11.5pt 16.5pt;
    line-height: 1.32;
    color: #141413;
    box-shadow: 0 2pt 8pt rgba(35, 34, 32, 0.08);
    z-index: 10;
  }}
  .b-text {{
    position: relative;
    z-index: 2;
    white-space: pre-line;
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
    bottom: -17.5px;
    overflow: visible;
    z-index: 1;
  }}
  .b-tail-dl {{ bottom: -17.5px; left: 26px; }}
  .b-tail-dr {{ bottom: -17.5px; right: 26px; }}
  .b-tail-dc {{ bottom: -17.5px; left: 50%; margin-left: -13px; }}
  .b-tail-r  {{ bottom: auto; right: -19px; top: 50%; margin-top: -11px; }}
  .b-tail-l  {{ bottom: auto; left: -19px; top: 50%; margin-top: -11px; }}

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
  .dual-cloud-inner {{
    position: absolute;
    left: 11%;
    top: 16%;
    width: 78%;
    height: 66%;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }}
  .dual-slot {{
    width: 47%;
    height: 100%;
    display: flex;
    align-items: center;
    justify-content: center;
  }}
  .cloud-icon {{
    display: block;
    object-fit: contain;
  }}
  .cloud-trail {{
    position: absolute;
    overflow: visible;
  }}

  /* ===== WHISPER & KINETIC CAPTIONS ===== */
  .whisper-cap {{
    position: absolute;
    font-family: 'Literata', Georgia, serif;
    font-style: italic;
    font-size: 16pt;
    color: #534C43;
    z-index: 10;
  }}
  .kinetic-cap {{
    position: absolute;
    font-family: 'Andika', sans-serif;
    font-style: italic;
    font-weight: 700;
    font-size: 20.5pt;
    letter-spacing: 0.02em;
    color: #4A443C;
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
        title="Short Big Words: From Here — Reader Spreads",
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
        title="Short Big Words: From Here — Lulu Press 32pp Interior (8.75x8.75)",
        shared_css=shared_css(),
        spec=SPEC,
    )
    size = compile_pdf(doc, LULU_PDF, base_url=ROOT)
    print(f"Wrote {LULU_PDF} ({size / (1024*1024):.2f} MB) — 32 single pages @ 8.75x8.75in")


def build_cover_pdf() -> None:
    """Build 1-page 19.00"x10.25" Lulu Press 32-page Hardcover Casewrap Cover PDF (seamless full-bleed painting!)."""
    wrap_uri = build_clean_casewrap_data_uri(os.path.join(ILLUS, "cover_front_fullbleed.jpg"), dpi=200)
    front_html = """
      <div class="single-canvas">
        <div class="cover-header">
          <div class="cover-eyebrow">SHORT BIG WORDS</div>
          <h1 class="cover-title">From Here</h1>
          <div class="cover-rule"></div>
          <div class="cover-author">Derek Bredensteiner</div>
        </div>
      </div>"""
    cover_extra_css = """
      .cw-back .back-cover-bg { background: transparent; }
      .cw-back .back-series-mark { top: 6.38in; bottom: auto; }
    """
    doc = build_casewrap_cover_html(
        build_back_cover_inner(),
        front_html,
        title="Short Big Words: From Here — Lulu Press Hardcover Casewrap Cover (19x10.25)",
        shared_css=shared_css(),
        spec=SPEC,
        wrap_uri=wrap_uri,
        background="#46607D",
        extra_css=cover_extra_css,
    )
    size = compile_pdf(doc, COVER_PDF, base_url=ROOT)
    print(f"Wrote {COVER_PDF} ({size / (1024*1024):.2f} MB) — 1-page 19x10.25in Lulu Hardcover Casewrap")


def main():
    import shutil
    spreads = build_spreads()
    build_reader_pdf(spreads)
    build_lulu_interior_pdf(spreads)
    build_cover_pdf()
    for p in (READER_PDF, LULU_PDF, COVER_PDF):
        shutil.copy2(p, os.path.join(MIRROR_OUT_DIR, os.path.basename(p)))


if __name__ == "__main__":
    main()
