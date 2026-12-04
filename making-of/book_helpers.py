#!/usr/bin/env python3
"""
Shared visual helpers, syntax-highlighted code blocks, and explicit-pixel
inline SVG diagrams for "Short Big Words: How It Was Made" (40pp, 8.5"x8.5").
"""
import html as html_lib
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(ROOT, ".."))
ASSETS = os.path.join(ROOT, "assets")
FONTS = os.path.join(ROOT, "fonts")
B1_FONTS = os.path.join(REPO, "book-1", "fonts")
B1_ILLUS = os.path.join(REPO, "book-1", "illustrations")
DOCS_ASSETS = os.path.join(REPO, "docs", "assets")
OUT_DIR = os.path.join(REPO, "docs", "downloads")


def uri(folder: str, filename: str) -> str:
    p = os.path.join(folder, filename)
    if not os.path.exists(p):
        raise FileNotFoundError(f"Missing asset: {p}")
    return f"file://{p}"


def asset_uri(filename: str) -> str:
    return uri(ASSETS, filename)


def b1_illus_uri(filename: str) -> str:
    return uri(B1_ILLUS, filename)


def docs_asset_uri(filename: str) -> str:
    return uri(DOCS_ASSETS, filename)


def font_uri(filename: str) -> str:
    if os.path.exists(os.path.join(FONTS, filename)):
        return uri(FONTS, filename)
    return uri(B1_FONTS, filename)


def folio_pair(left_num: int, right_num: int, section_label: str, dark: bool = False) -> str:
    """Running foot & outer-aligned folios inside the bottom safe zone (y=8.00in)."""
    cls = "folio-bar folio-dark" if dark else "folio-bar"
    sec = html_lib.escape(section_label)
    return f"""
    <div class="{cls} folio-left">
      <span class="folio-num">{left_num}</span>
      <span class="folio-sep">&middot;</span>
      <span class="folio-sec">{sec}</span>
    </div>
    <div class="{cls} folio-right">
      <span class="folio-sec">HOW IT WAS MADE</span>
      <span class="folio-sep">&middot;</span>
      <span class="folio-num">{right_num}</span>
    </div>"""


def page_header(eyebrow: str, title: str, dark: bool = False, compact: bool = False) -> str:
    cls = "pg-head" + (" pg-head-dark" if dark else "") + (" pg-head-compact" if compact else "")
    eb_html = f'<div class="pg-eyebrow">{html_lib.escape(eyebrow)}</div>' if eyebrow else ""
    return f"""
    <div class="{cls}">
      {eb_html}
      <h2 class="pg-title">{title}</h2>
    </div>"""


def code_panel(
    lines_html: list[str],
    title: str = "",
    badge: str = "",
    font_pt: float = 8.2,
    line_height: float = 1.44,
    extra_cls: str = "",
) -> str:
    """High-contrast twilight code panel (#212F4B, JetBrains Mono Medium >=7.4:1)."""
    header = ""
    if title or badge:
        b_html = f'<span class="cp-badge">{html_lib.escape(badge)}</span>' if badge else ""
        header = f"""
        <div class="cp-header">
          <div class="cp-dots"><span></span><span></span><span></span></div>
          <span class="cp-title">{html_lib.escape(title)}</span>
          {b_html}
        </div>"""
    body = "\n".join(lines_html)
    return f"""
    <div class="code-panel {extra_cls}">
      {header}
      <pre class="cp-pre" style="font-size:{font_pt:.1f}pt; line-height:{line_height:.2f};">{body}</pre>
    </div>"""


def studio_emblem_svg(size_px: int = 68, dark: bool = False) -> str:
    """Minimalist studio mark: glowing firefly + drafting bracket & tiny pencil."""
    ink = "#F5F2EB" if dark else "#232220"
    accent = "#F5CA5C" if dark else "#2F5D8C"
    wing_fill = "#212F4B" if dark else "#FAF6EE"
    return f"""
    <svg width="{size_px}" height="{size_px}" viewBox="0 0 80 80">
      <path d="M 18,22 L 10,40 L 18,58" fill="none" stroke="{accent}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" opacity="0.82"/>
      <path d="M 62,22 L 70,40 L 62,58" fill="none" stroke="{accent}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" opacity="0.82"/>
      <circle cx="40" cy="43" r="21" fill="#F2C14E" opacity="0.18"/>
      <circle cx="40" cy="43" r="13" fill="#F2C14E" opacity="0.32"/>
      <circle cx="40" cy="43" r="6" fill="#F6D063"/>
      <ellipse cx="40" cy="38" rx="3.4" ry="5.5" fill="none" stroke="{ink}" stroke-width="1.7"/>
      <path d="M 37.5,35 C 29,28 27,36 36.5,39" fill="{wing_fill}" stroke="{ink}" stroke-width="1.5"/>
      <path d="M 42.5,35 C 51,28 53,36 43.5,39" fill="{wing_fill}" stroke="{ink}" stroke-width="1.5"/>
      <line x1="25" y1="67" x2="55" y2="67" stroke="{accent}" stroke-width="1.4" stroke-dasharray="3 3" opacity="0.65"/>
    </svg>"""


def cover_blueprint_overlay_svg() -> str:
    """Whisper-quiet 20%-opacity drafting schematic floating in Cover mid-sky (y=3.05..5.25in)."""
    return """
    <svg width="720" height="216" viewBox="0 0 720 216">
      <g stroke="#DCE8FA" stroke-width="1.1" fill="none" opacity="0.22">
        <!-- faint drafting grid -->
        <line x1="36" y1="24" x2="684" y2="24" stroke-dasharray="2 6"/>
        <line x1="36" y1="108" x2="684" y2="108" stroke-dasharray="2 6"/>
        <line x1="36" y1="192" x2="684" y2="192" stroke-dasharray="2 6"/>
        <line x1="360" y1="10" x2="360" y2="206" stroke-dasharray="4 5"/>
      </g>
      <!-- Left: schematic scalloped dashed thought cloud -->
      <g transform="translate(52, 28)">
        <path d="M 42,102 C 18,104 6,86 14,66 C 8,44 28,26 52,32 C 64,12 96,10 112,26 C 132,14 162,24 166,46 C 182,52 182,78 166,90 C 164,106 144,112 126,104 C 110,114 86,114 72,106 C 60,112 48,108 42,102 Z"
              fill="rgba(156,201,240,0.06)" stroke="#9CC9F0" stroke-width="1.6" stroke-dasharray="7 5" opacity="0.42"/>
        <circle cx="96" cy="126" r="5" fill="none" stroke="#9CC9F0" stroke-width="1.3" opacity="0.35"/>
        <circle cx="102" cy="142" r="3" fill="none" stroke="#9CC9F0" stroke-width="1.2" opacity="0.30"/>
        <!-- registration tick & tiny coordinate -->
        <line x1="8" y1="10" x2="18" y2="10" stroke="#F5CA5C" stroke-width="1.1" opacity="0.45"/>
        <line x1="13" y1="5" x2="13" y2="15" stroke="#F5CA5C" stroke-width="1.1" opacity="0.45"/>
        <text x="24" y="14" font-family="JetBrains Mono, monospace" font-size="9.5" fill="#F5CA5C" opacity="0.42">x: 1.15"  y: 0.65"</text>
      </g>
      <!-- Center connector -->
      <g stroke="#F5CA5C" stroke-width="1.2" fill="none" opacity="0.30">
        <line x1="254" y1="92" x2="424" y2="92" stroke-dasharray="4 4"/>
        <circle cx="254" cy="92" r="3" fill="#F5CA5C"/>
        <circle cx="424" cy="92" r="3" fill="#F5CA5C"/>
      </g>
      <!-- Right: schematic speech bubble + tail vector geometry -->
      <g transform="translate(442, 46)">
        <rect x="0" y="0" width="218" height="72" rx="16" fill="rgba(245,242,235,0.05)" stroke="#F5F2EB" stroke-width="1.6" opacity="0.38"/>
        <path d="M 38,72 L 26,90 L 56,72" fill="none" stroke="#F5F2EB" stroke-width="1.6" opacity="0.38"/>
        <line x1="20" y1="28" x2="176" y2="28" stroke="#F5F2EB" stroke-width="2" stroke-linecap="round" opacity="0.22"/>
        <line x1="20" y1="46" x2="134" y2="46" stroke="#F5F2EB" stroke-width="2" stroke-linecap="round" opacity="0.18"/>
        <text x="128" y="94" font-family="JetBrains Mono, monospace" font-size="9.5" fill="#9CC9F0" opacity="0.40">&lt;/svg&gt;  8.75" bleed</text>
      </g>
    </svg>"""


def corner_ticks_svg(w_px: int = 708, h_px: int = 720, dark: bool = False) -> str:
    """Subtle drafting registration marks cleanly inside safe trim."""
    c = "#B4C2D8" if dark else "#9E9689"
    op = "0.35" if dark else "0.42"
    m = 14
    return f"""
    <svg class="corner-ticks" width="{w_px}" height="{h_px}" viewBox="0 0 {w_px} {h_px}">
      <g stroke="{c}" stroke-width="1.1" fill="none" opacity="{op}">
        <path d="M 0,{m} L 0,0 L {m},0"/>
        <path d="M {w_px-m},0 L {w_px},0 L {w_px},{m}"/>
        <path d="M 0,{h_px-m} L 0,{h_px} L {m},{h_px}"/>
        <path d="M {w_px-m},{h_px} L {w_px},{h_px} L {w_px},{h_px-m}"/>
      </g>
    </svg>"""


def mini_cloud_svg(w_px: int = 128, h_px: int = 86, stroke: str = "#2F5D8C", fill: str = "#E8F0F6") -> str:
    return f"""
    <svg width="{w_px}" height="{h_px}" viewBox="0 0 280 195">
      <path d="M 68,150 C 34,152 16,126 26,96 C 18,64 46,38 82,46 C 98,18 144,14 166,38 C 194,20 236,34 242,66 C 266,76 266,114 244,132 C 242,154 212,162 188,152 C 166,166 130,166 112,154 C 96,162 78,158 68,150 Z"
            fill="{fill}" stroke="{stroke}" stroke-width="3.2" stroke-dasharray="9 6" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>"""


def barcode_svg(w_px: int = 190, h_px: int = 28) -> str:
    """Crisp vector airline boarding-pass barcode for Spread 10."""
    bars = [2,1,3,1,1,2,3,1,2,1,1,3,2,1,2,2,1,3,1,2,1,1,2,3,1,2,1,3,1,1,2,2,1,3,2,1,1,2,1,3,2,1,2,1,1,2]
    rects = []
    x = 2
    for idx, bw in enumerate(bars):
        if idx % 2 == 0:
            rects.append(f'<rect x="{x}" y="0" width="{bw * 2}" height="{h_px}" fill="#141413"/>')
        x += bw * 2 + 1
    return f'<svg width="{w_px}" height="{h_px}" viewBox="0 0 {x + 2} {h_px}">{"".join(rects)}</svg>'


def lab_slider_svg(val_pct: float, lo_pct: float = 20, hi_pct: float = 80, ok: bool = True) -> str:
    """Mini clinical reference-range slider bar for Spread 10 Lab Report."""
    col = "#4E7A65" if ok else "#B85233"
    cx = int(round(val_pct))
    return f"""
    <svg width="92" height="12" viewBox="0 0 100 14">
      <line x1="4" y1="7" x2="96" y2="7" stroke="#D8D2C5" stroke-width="2.5" stroke-linecap="round"/>
      <rect x="{lo_pct}" y="3.5" width="{hi_pct - lo_pct}" height="7" rx="3.5" fill="#DCE9E1"/>
      <circle cx="{cx}" cy="7" r="4" fill="{col}"/>
    </svg>"""


def pitching_zone_svg() -> str:
    """Crisp RHP strike-zone + pitch movement scatter SVG for Spread 10 Scouting Card."""
    return """
    <svg width="114" height="96" viewBox="0 0 130 110">
      <!-- Outer zone grid -->
      <rect x="26" y="14" width="78" height="78" fill="#F4F1E8" stroke="#8C8579" stroke-width="1.2"/>
      <!-- 3x3 strike zone -->
      <rect x="42" y="28" width="46" height="50" fill="#FAF6EE" stroke="#232220" stroke-width="1.5"/>
      <line x1="57.3" y1="28" x2="57.3" y2="78" stroke="#C5BEB0" stroke-width="0.9"/>
      <line x1="72.6" y1="28" x2="72.6" y2="78" stroke="#C5BEB0" stroke-width="0.9"/>
      <line x1="42" y1="44.6" x2="88" y2="44.6" stroke="#C5BEB0" stroke-width="0.9"/>
      <line x1="42" y1="61.3" x2="88" y2="61.3" stroke="#C5BEB0" stroke-width="0.9"/>
      <!-- Home plate -->
      <polygon points="52,98 78,98 78,103 65,108 52,103" fill="#E8E2D4" stroke="#5D574E" stroke-width="1.1"/>
      <!-- 4-Seam high-ride cluster (slate blue) -->
      <circle cx="62" cy="34" r="3.6" fill="#2F5D8C" opacity="0.88"/>
      <circle cx="69" cy="31" r="3.6" fill="#2F5D8C" opacity="0.88"/>
      <circle cx="56" cy="37" r="3.6" fill="#2F5D8C" opacity="0.88"/>
      <circle cx="74" cy="36" r="3.6" fill="#2F5D8C" opacity="0.88"/>
      <!-- Slider glove-side bite (terracotta) -->
      <circle cx="84" cy="69" r="3.6" fill="#B85233" opacity="0.90"/>
      <circle cx="91" cy="73" r="3.6" fill="#B85233" opacity="0.90"/>
      <circle cx="87" cy="64" r="3.6" fill="#B85233" opacity="0.90"/>
      <!-- Changeup arm-side fade (sage) -->
      <circle cx="44" cy="72" r="3.6" fill="#4E7A65" opacity="0.90"/>
      <circle cx="38" cy="77" r="3.6" fill="#4E7A65" opacity="0.90"/>
      <text x="65" y="10" text-anchor="middle" font-family="Lexend, sans-serif" font-size="7.5" fill="#6D665C">CATCHER VIEW · RHP</text>
    </svg>"""


def pitch_tunnel_svg() -> str:
    """Tufte SVG pitch-tunnel & spread-mechanics parallel diagram for Spread 17, p. 34."""
    return """
    <svg width="676" height="176" viewBox="0 0 676 176">
      <!-- Left half: Baseball Pitch Tunnel Telemetry -->
      <rect x="0" y="0" width="326" height="176" rx="10" fill="#F3EEE2" stroke="#D8D0C0" stroke-width="1.2"/>
      <text x="16" y="21" font-family="Lexend, sans-serif" font-size="8.5" font-weight="600" letter-spacing="0.8" fill="#2F5D8C">BASEBALL · HIGH-SPEED PITCH DESIGN</text>
      <!-- Mound to plate baseline -->
      <line x1="26" y1="138" x2="302" y2="138" stroke="#BEB6A6" stroke-width="1.1" stroke-dasharray="3 3"/>
      <!-- Tunnel window -->
      <rect x="132" y="42" width="12" height="62" rx="4" fill="#F2C14E" opacity="0.28" stroke="#D49A2A" stroke-width="1.1"/>
      <text x="138" y="36" text-anchor="middle" font-family="Lexend, sans-serif" font-size="7.5" fill="#8A6414">TUNNEL</text>
      <!-- Release dot -->
      <circle cx="34" cy="62" r="4.5" fill="#232220"/>
      <text x="34" y="50" text-anchor="middle" font-family="Lexend, sans-serif" font-size="7.5" fill="#534C43">RELEASE</text>
      <!-- Flat/backup slider (dashed terracotta) -->
      <path d="M 34,62 Q 152,66 286,86" fill="none" stroke="#B85233" stroke-width="1.8" stroke-dasharray="5 4"/>
      <circle cx="286" cy="86" r="4.2" fill="#B85233"/>
      <text x="166" y="58" font-family="Andika, sans-serif" font-size="8.2" fill="#B85233">flat gyro spin (hangs)</text>
      <!-- Tuned 85-mph slider (solid slate blue) -->
      <path d="M 34,62 Q 154,68 286,124" fill="none" stroke="#2F5D8C" stroke-width="2.4"/>
      <circle cx="286" cy="124" r="4.6" fill="#2F5D8C"/>
      <text x="92" y="128" font-family="Andika, sans-serif" font-size="8.2" font-weight="700" fill="#2F5D8C">2 mm seam shift &rarr; sharp sweep</text>
      <!-- Strike zone edge -->
      <rect x="278" y="68" width="24" height="62" fill="none" stroke="#534C43" stroke-width="1.2"/>
      <text x="16" y="162" font-family="Andika, sans-serif" font-size="9" fill="#534C43">Cameras expose invisible spin so one tweak is testable.</text>

      <!-- Right half: Book 1 Layout Telemetry -->
      <rect x="350" y="0" width="326" height="176" rx="10" fill="#F3EEE2" stroke="#D8D0C0" stroke-width="1.2"/>
      <text x="366" y="21" font-family="Lexend, sans-serif" font-size="8.5" font-weight="600" letter-spacing="0.8" fill="#4E7A65">BOOK 1 · VISUAL PROOFING TELEMETRY</text>
      <!-- Mini open spread box -->
      <rect x="372" y="36" width="282" height="102" rx="4" fill="#FAF6EE" stroke="#232220" stroke-width="1.3"/>
      <line x1="513" y1="36" x2="513" y2="138" stroke="#C7BFB0" stroke-width="1.2" stroke-dasharray="3 3"/>
      <!-- 4 mini staircase bubbles -->
      <rect x="392" y="45" width="76" height="16" rx="6" fill="#E8F0F6" stroke="#2F5D8C" stroke-width="1.3"/>
      <rect x="416" y="67" width="68" height="16" rx="6" fill="#F8EAE4" stroke="#B85233" stroke-width="1.3"/>
      <rect x="530" y="88" width="78" height="16" rx="6" fill="#E8F0F6" stroke="#2F5D8C" stroke-width="1.3"/>
      <rect x="546" y="110" width="84" height="16" rx="6" fill="#F8EAE4" stroke="#B85233" stroke-width="1.3"/>
      <!-- Staircase arrow -->
      <path d="M 430,61 L 444,67 M 484,78 L 530,93 M 568,104 L 580,110" fill="none" stroke="#4E7A65" stroke-width="1.8" stroke-linecap="round"/>
      <text x="382" y="56" font-family="Lexend, sans-serif" font-size="8" font-weight="700" fill="#2F5D8C">1</text>
      <text x="406" y="78" font-family="Lexend, sans-serif" font-size="8" font-weight="700" fill="#B85233">2</text>
      <text x="520" y="99" font-family="Lexend, sans-serif" font-size="8" font-weight="700" fill="#2F5D8C">3</text>
      <text x="536" y="121" font-family="Lexend, sans-serif" font-size="8" font-weight="700" fill="#B85233">4</text>
      <text x="366" y="162" font-family="Andika, sans-serif" font-size="9" fill="#534C43">Rendered proofs expose invisible reading-order bugs.</text>
    </svg>"""


def broken_axis_timeline_svg() -> str:
    """Tufte Broken-Axis Microscope Zoom for Spread 3, p. 6 (22 months exploding into 2h 17m)."""
    return """
    <svg width="690" height="176" viewBox="0 0 690 176">
      <!-- Top Bar: Clock A (22 Months) -->
      <text x="0" y="14" font-family="Lexend, sans-serif" font-size="9.2" font-weight="600" letter-spacing="0.5" fill="#2F5D8C">CLOCK A · 22 MONTHS OF HUMAN THINKING (JAN 2025 – DEC 2026)</text>
      <text x="690" y="14" text-anchor="end" font-family="Lexend, sans-serif" font-size="8.2" font-weight="600" fill="#9E6910">Dec 1–2 (zoomed 7,000&times;)</text>
      <rect x="0" y="23" width="690" height="25" rx="5" fill="#E8F0F6" stroke="#2F5D8C" stroke-width="1.5"/>
      <!-- Milestone ticks on Clock A -->
      <circle cx="14" cy="35.5" r="4.5" fill="#2F5D8C"/>
      <circle cx="54" cy="35.5" r="4" fill="#2F5D8C"/>
      <circle cx="385" cy="35.5" r="4" fill="#2F5D8C"/>
      <circle cx="432" cy="35.5" r="4.5" fill="#2F5D8C"/>
      <!-- Glowing sliver at right tip representing Dec 1-2 build -->
      <rect x="676" y="23" width="14" height="25" rx="3" fill="#F2C14E" stroke="#B87A14" stroke-width="1.4"/>
      <text x="14" y="61" font-family="Lexend, sans-serif" font-size="8" fill="#534C43">Jan '25</text>
      <text x="385" y="61" text-anchor="middle" font-family="Lexend, sans-serif" font-size="8" fill="#534C43">Jan '26</text>
      <text x="438" y="61" font-family="Lexend, sans-serif" font-size="8" fill="#534C43">Mar '26</text>

      <!-- Exploding dashed leader cone cleanly in open band y=48..100 -->
      <polygon points="676,48 690,48 690,104 0,104" fill="#F2C14E" opacity="0.11"/>
      <line x1="676" y1="48" x2="2" y2="104" stroke="#D49A2A" stroke-width="1.3" stroke-dasharray="5 4"/>
      <line x1="690" y1="48" x2="688" y2="104" stroke="#D49A2A" stroke-width="1.3" stroke-dasharray="5 4"/>

      <!-- Bottom Bar: Clock B (Dec 1-2 Build: ~2h 17m active / 2h 52m elapsed) -->
      <rect x="0" y="104" width="234" height="28" rx="4" fill="#2F5D8C"/>
      <text x="117" y="121" text-anchor="middle" font-family="Lexend, sans-serif" font-size="8.5" font-weight="600" fill="#FAF6EE">46m · First Complete Book</text>
      <rect x="238" y="108" width="54" height="20" rx="3" fill="#EAE4D7" stroke="#C8C0B0" stroke-width="1" stroke-dasharray="3 2"/>
      <text x="265" y="121" text-anchor="middle" font-family="Lexend, sans-serif" font-size="7.5" fill="#787064">read</text>
      <rect x="296" y="104" width="210" height="28" rx="4" fill="#B85233"/>
      <text x="401" y="121" text-anchor="middle" font-family="Lexend, sans-serif" font-size="8.5" font-weight="600" fill="#FAF6EE">60m · Human Edits &amp; Sweep</text>
      <rect x="510" y="108" width="46" height="20" rx="3" fill="#EAE4D7" stroke="#C8C0B0" stroke-width="1" stroke-dasharray="3 2"/>
      <text x="533" y="121" text-anchor="middle" font-family="Lexend, sans-serif" font-size="7.5" fill="#787064">domain</text>
      <rect x="560" y="104" width="130" height="28" rx="4" fill="#4E7A65"/>
      <text x="625" y="121" text-anchor="middle" font-family="Lexend, sans-serif" font-size="8.5" font-weight="600" fill="#FAF6EE">31m · Site Live</text>

      <text x="0" y="146" font-family="Lexend, sans-serif" font-size="8" fill="#534C43">11:17 PM</text>
      <text x="234" y="146" text-anchor="middle" font-family="Lexend, sans-serif" font-size="8" fill="#534C43">12:03 AM</text>
      <text x="506" y="146" text-anchor="middle" font-family="Lexend, sans-serif" font-size="8" fill="#534C43">1:21 AM</text>
      <text x="690" y="146" text-anchor="end" font-family="Lexend, sans-serif" font-size="8" fill="#534C43">2:09 AM</text>
      <text x="0" y="166" font-family="Lexend, sans-serif" font-size="9.0" font-weight="600" letter-spacing="0.5" fill="#B85233">CLOCK B · ACTIVE BUILD &amp; SITE LAUNCH (~2H 17M ACTIVE · 2H 52M ELAPSED)</text>
    </svg>"""


def qa_loop_svg() -> str:
    """5-node circular visual feedback loop diagram for Spread 13, p. 26."""
    return """
    <svg width="690" height="252" viewBox="0 0 690 252">
      <!-- Outer loop arrows -->
      <path d="M 190,46 L 265,46" fill="none" stroke="#2F5D8C" stroke-width="2.2" stroke-linecap="round"/>
      <polygon points="265,41 275,46 265,51" fill="#2F5D8C"/>

      <path d="M 425,46 L 498,46" fill="none" stroke="#2F5D8C" stroke-width="2.2" stroke-linecap="round"/>
      <polygon points="498,41 508,46 498,51" fill="#2F5D8C"/>

      <path d="M 598,84 L 598,136 Q 598,154 580,154 L 538,154" fill="none" stroke="#B85233" stroke-width="2.2" stroke-linecap="round"/>
      <polygon points="538,149 528,154 538,159" fill="#B85233"/>

      <path d="M 358,154 L 298,154" fill="none" stroke="#4E7A65" stroke-width="2.2" stroke-linecap="round"/>
      <polygon points="298,149 288,154 298,159" fill="#4E7A65"/>

      <path d="M 102,154 L 78,154 Q 60,154 60,136 L 60,94" fill="none" stroke="#4E7A65" stroke-width="2.2" stroke-dasharray="5 4" stroke-linecap="round"/>
      <polygon points="55,94 60,84 65,94" fill="#4E7A65"/>

      <!-- Node 1 -->
      <rect x="14" y="14" width="174" height="66" rx="10" fill="#E8F0F6" stroke="#2F5D8C" stroke-width="1.8"/>
      <text x="28" y="34" font-family="Lexend, sans-serif" font-size="8.5" font-weight="700" fill="#2F5D8C">01 · EDIT CODE</text>
      <text x="28" y="51" font-family="Andika, sans-serif" font-size="10.5" fill="#141413">Adjust coordinates</text>
      <text x="28" y="66" font-family="Andika, sans-serif" font-size="10.5" fill="#141413">in build_book.py</text>

      <!-- Node 2 -->
      <rect x="276" y="14" width="148" height="66" rx="10" fill="#E8F0F6" stroke="#2F5D8C" stroke-width="1.8"/>
      <text x="290" y="34" font-family="Lexend, sans-serif" font-size="8.5" font-weight="700" fill="#2F5D8C">02 · COMPILE</text>
      <text x="290" y="51" font-family="Andika, sans-serif" font-size="10.5" fill="#141413">WeasyPrint builds</text>
      <text x="290" y="66" font-family="Andika, sans-serif" font-size="10.5" fill="#141413">all three PDFs</text>

      <!-- Node 3 -->
      <rect x="510" y="14" width="166" height="66" rx="10" fill="#F8EAE4" stroke="#B85233" stroke-width="1.8"/>
      <text x="524" y="34" font-family="Lexend, sans-serif" font-size="8.5" font-weight="700" fill="#B85233">03 · RASTERIZE</text>
      <text x="524" y="51" font-family="Andika, sans-serif" font-size="10.5" fill="#141413">Poppler turns every</text>
      <text x="524" y="66" font-family="Andika, sans-serif" font-size="10.5" fill="#141413">page into a PNG</text>

      <!-- Node 4 (Bottom Right) -->
      <rect x="358" y="120" width="170" height="72" rx="10" fill="#FFF7E2" stroke="#D49A2A" stroke-width="2"/>
      <text x="372" y="140" font-family="Lexend, sans-serif" font-size="8.5" font-weight="700" fill="#9E6910">04 · LOOK AT PIXELS</text>
      <text x="372" y="157" font-family="Andika, sans-serif" font-size="10.5" fill="#141413">Multimodal AI opens</text>
      <text x="372" y="173" font-family="Andika, sans-serif" font-size="10.5" fill="#141413">each rendered image</text>

      <!-- Node 5 (Bottom Left) -->
      <rect x="102" y="120" width="184" height="72" rx="10" fill="#EAF2EC" stroke="#4E7A65" stroke-width="1.8"/>
      <text x="116" y="140" font-family="Lexend, sans-serif" font-size="8.5" font-weight="700" fill="#4E7A65">05 · SPOT &amp; FIX</text>
      <text x="116" y="157" font-family="Andika, sans-serif" font-size="10.5" fill="#141413">Catch overlaps, clips,</text>
      <text x="116" y="173" font-family="Andika, sans-serif" font-size="10.5" fill="#141413">or vanished shapes</text>

      <!-- Center note -->
      <text x="345" y="232" text-anchor="middle" font-family="Literata, Georgia, serif" font-style="italic" font-size="11.5" fill="#534C43">Repeat until every spread and single-page print cut passes visual inspection.</text>
    </svg>"""


def prepress_blueprint_svg() -> str:
    """Large 17.25x8.75 master canvas blueprint diagram on twilight slate for Spread 12, p. 24."""
    return """
    <svg width="690" height="360" viewBox="0 0 690 360">
      <!-- Outer bleed box (17.25 x 8.75 scaled: 580 x 294 centered at x=55, y=28) -->
      <rect x="55" y="28" width="580" height="294" fill="#18233A" stroke="#F2A288" stroke-width="2" stroke-dasharray="7 4"/>
      <!-- Trim box (17.0 x 8.5 -> inset 6px) -->
      <rect x="63" y="36" width="564" height="278" fill="#212F4B" stroke="#F5F2EB" stroke-width="1.6"/>
      <!-- Left & right live safe zones -->
      <rect x="82" y="55" width="236" height="240" fill="rgba(156,201,240,0.08)" stroke="#9CC9F0" stroke-width="1.2" stroke-dasharray="4 3"/>
      <rect x="372" y="55" width="236" height="240" fill="rgba(156,201,240,0.08)" stroke="#9CC9F0" stroke-width="1.2" stroke-dasharray="4 3"/>
      <!-- Center spine no-fly zone (1.25" = 42px) -->
      <rect x="324" y="36" width="42" height="278" fill="rgba(245,202,92,0.14)" stroke="#F5CA5C" stroke-width="1.1" stroke-dasharray="3 3"/>
      <!-- Center fold line -->
      <line x1="345" y1="22" x2="345" y2="332" stroke="#F5CA5C" stroke-width="1.8"/>

      <!-- Labels inside blueprint -->
      <text x="345" y="16" text-anchor="middle" font-family="Lexend, sans-serif" font-size="9.5" font-weight="600" fill="#F5CA5C">SPINE FOLD (x = 8.625") · 1.25" NO-FLY GUTTER</text>
      <text x="64" y="21" font-family="JetBrains Mono, monospace" font-size="8.5" fill="#F2A288">0.125" BLEED RIM</text>
      <text x="626" y="21" text-anchor="end" font-family="JetBrains Mono, monospace" font-size="8.5" fill="#F5F2EB">MASTER: 17.25" &times; 8.75"</text>

      <!-- Left page annotations -->
      <text x="200" y="92" text-anchor="middle" font-family="Lexend, sans-serif" font-size="11" font-weight="600" fill="#F5F2EB">VERSO (LEFT PAGE)</text>
      <text x="200" y="110" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="9" fill="#9CC9F0">Safe text zone: 7.375" wide</text>
      <!-- Mini Pip cloud & bubble schematic -->
      <rect x="116" y="132" width="72" height="42" rx="18" fill="none" stroke="#9CC9F0" stroke-width="1.5" stroke-dasharray="5 4"/>
      <rect x="196" y="156" width="96" height="32" rx="8" fill="rgba(245,242,235,0.10)" stroke="#F5F2EB" stroke-width="1.4"/>
      <text x="244" y="176" text-anchor="middle" font-family="Andika, sans-serif" font-size="9" fill="#F5F2EB">It's getting dark.</text>
      <text x="200" y="226" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="8.5" fill="#B4C2D8">Lulu Left Cut: x = 0" .. 8.75"</text>
      <path d="M 57,244 L 351,244" stroke="#9CE0BE" stroke-width="2" fill="none"/>
      <line x1="57" y1="238" x2="57" y2="250" stroke="#9CE0BE" stroke-width="2"/>
      <line x1="351" y1="238" x2="351" y2="250" stroke="#9CE0BE" stroke-width="2"/>
      <text x="204" y="261" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="8.5" font-weight="600" fill="#9CE0BE">.clip-left (keeps 0.125" inner bleed)</text>

      <!-- Right page annotations -->
      <text x="490" y="92" text-anchor="middle" font-family="Lexend, sans-serif" font-size="11" font-weight="600" fill="#F5F2EB">RECTO (RIGHT PAGE)</text>
      <text x="490" y="110" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="9" fill="#9CC9F0">Safe text zone: 7.375" wide</text>
      <rect x="442" y="136" width="92" height="48" rx="20" fill="none" stroke="#F2A288" stroke-width="1.5" stroke-dasharray="5 4"/>
      <text x="490" y="226" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="8.5" fill="#B4C2D8">Lulu Right Cut: shift left -8.50"</text>
      <path d="M 339,274 L 633,274" stroke="#F5CA5C" stroke-width="2" fill="none"/>
      <line x1="339" y1="268" x2="339" y2="280" stroke="#F5CA5C" stroke-width="2"/>
      <line x1="633" y1="268" x2="633" y2="280" stroke="#F5CA5C" stroke-width="2"/>
      <text x="486" y="290" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="8.5" font-weight="600" fill="#F5CA5C">.clip-right (keeps 0.125" inner bleed)</text>

      <!-- Bottom Reader Spread trim bracket -->
      <path d="M 63,344 L 627,344" stroke="#9CC9F0" stroke-width="1.8" fill="none"/>
      <line x1="63" y1="338" x2="63" y2="350" stroke="#9CC9F0" stroke-width="1.8"/>
      <line x1="627" y1="338" x2="627" y2="350" stroke="#9CC9F0" stroke-width="1.8"/>
      <text x="345" y="357" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="8.5" fill="#9CC9F0">Reader Spreads PDF: .trim-shift (-0.125") &rarr; exact 17.0" &times; 8.5" screen view</text>
    </svg>"""


def fresh_chat_diagram_svg() -> str:
    """Visual diagram for Spread 5, p. 10: Author Bias vs. 3 Blank-Slate Critics."""
    return """
    <svg width="690" height="292" viewBox="0 0 690 292">
      <!-- Top Box: Single Chat Bias -->
      <rect x="0" y="0" width="690" height="86" rx="10" fill="#F8EAE4" stroke="#B85233" stroke-width="1.5"/>
      <text x="18" y="22" font-family="Lexend, sans-serif" font-size="9" font-weight="700" letter-spacing="0.6" fill="#B85233">THE SINGLE-CHAT TRAP</text>
      <rect x="18" y="34" width="166" height="38" rx="6" fill="#FAF6EE" stroke="#B85233" stroke-width="1.2"/>
      <text x="101" y="57" text-anchor="middle" font-family="Andika, sans-serif" font-size="10.5" fill="#141413">Writes Draft 1</text>
      <line x1="184" y1="53" x2="236" y2="53" stroke="#B85233" stroke-width="1.8"/>
      <polygon points="236,48 246,53 236,58" fill="#B85233"/>
      <rect x="248" y="34" width="194" height="38" rx="6" fill="#FAF6EE" stroke="#B85233" stroke-width="1.2"/>
      <text x="345" y="57" text-anchor="middle" font-family="Andika, sans-serif" font-size="10.5" fill="#141413">Remembers its own rationale</text>
      <line x1="442" y1="53" x2="486" y2="53" stroke="#B85233" stroke-width="1.8"/>
      <polygon points="486,48 496,53 486,58" fill="#B85233"/>
      <rect x="498" y="34" width="174" height="38" rx="6" fill="#B85233"/>
      <text x="585" y="57" text-anchor="middle" font-family="Andika, sans-serif" font-size="10.5" font-weight="700" fill="#FAF6EE">&ldquo;Looks great to me!&rdquo;</text>

      <!-- Bottom Box: 3 Blank-Slate Critics -->
      <rect x="0" y="104" width="690" height="188" rx="10" fill="#EAF2EC" stroke="#4E7A65" stroke-width="1.6"/>
      <text x="18" y="126" font-family="Lexend, sans-serif" font-size="9" font-weight="700" letter-spacing="0.6" fill="#4E7A65">WHAT WE DID INSTEAD · THREE BLANK-SLATE SUB-CHATS IN PARALLEL</text>

      <!-- Draft 1 input node -->
      <rect x="18" y="168" width="114" height="72" rx="8" fill="#FAF6EE" stroke="#2F5D8C" stroke-width="1.6"/>
      <text x="75" y="196" text-anchor="middle" font-family="Lexend, sans-serif" font-size="10" font-weight="700" fill="#2F5D8C">DRAFT 1</text>
      <text x="75" y="214" text-anchor="middle" font-family="Andika, sans-serif" font-size="9.5" fill="#534C43">sent cold with</text>
      <text x="75" y="228" text-anchor="middle" font-family="Andika, sans-serif" font-size="9.5" fill="#534C43">zero chat history</text>

      <!-- Fan-out arrows -->
      <path d="M 132,190 L 182,158 M 132,204 L 182,204 M 132,218 L 182,250" fill="none" stroke="#4E7A65" stroke-width="1.7"/>
      <polygon points="180,153 190,155 184,163" fill="#4E7A65"/>
      <polygon points="182,199 192,204 182,209" fill="#4E7A65"/>
      <polygon points="184,245 190,253 180,255" fill="#4E7A65"/>

      <!-- 3 Critic Pills -->
      <rect x="192" y="138" width="298" height="36" rx="7" fill="#FAF6EE" stroke="#2F5D8C" stroke-width="1.4"/>
      <text x="206" y="160" font-family="Lexend, sans-serif" font-size="9" font-weight="700" fill="#2F5D8C">1. AGE-3 BEDTIME TESTER</text>
      <text x="366" y="160" font-family="Andika, sans-serif" font-size="9.5" fill="#534C43">memory &amp; read-aloud</text>

      <rect x="192" y="186" width="298" height="36" rx="7" fill="#FAF6EE" stroke="#B85233" stroke-width="1.4"/>
      <text x="206" y="208" font-family="Lexend, sans-serif" font-size="9" font-weight="700" fill="#B85233">2. WORD-MEANING CRITIC</text>
      <text x="366" y="208" font-family="Andika, sans-serif" font-size="9.5" fill="#534C43">logic &amp; exact edges</text>

      <rect x="192" y="234" width="298" height="36" rx="7" fill="#FAF6EE" stroke="#4E7A65" stroke-width="1.4"/>
      <text x="206" y="256" font-family="Lexend, sans-serif" font-size="9" font-weight="700" fill="#4E7A65">3. PICTURE-BOOK EDITOR</text>
      <text x="366" y="256" font-family="Andika, sans-serif" font-size="9.5" fill="#534C43">staging &amp; page turns</text>

      <!-- Converge arrows -->
      <path d="M 490,156 L 538,192 M 490,204 L 538,204 M 490,252 L 538,216" fill="none" stroke="#4E7A65" stroke-width="1.7"/>
      <polygon points="536,199 546,204 536,209" fill="#4E7A65"/>

      <!-- Hard exit gate -->
      <rect x="548" y="164" width="124" height="80" rx="8" fill="#4E7A65"/>
      <text x="610" y="191" text-anchor="middle" font-family="Lexend, sans-serif" font-size="11" font-weight="700" fill="#FAF6EE">11 FIXES</text>
      <text x="610" y="209" text-anchor="middle" font-family="Andika, sans-serif" font-size="9.5" fill="#EAF2EC">Zero [BLOCKING]</text>
      <text x="610" y="224" text-anchor="middle" font-family="Andika, sans-serif" font-size="9.5" fill="#EAF2EC">bugs survive to art</text>
    </svg>"""


def staging_diagrams_svg() -> dict[str, str]:
    """Three crisp schematic mini-diagrams for Spread 6, p. 12."""
    cloning = """
    <svg width="268" height="108" viewBox="0 0 268 108">
      <rect x="2" y="18" width="118" height="72" rx="5" fill="#F8EAE4" stroke="#B85233" stroke-width="1.3"/>
      <line x1="61" y1="18" x2="61" y2="90" stroke="#D9B7AB" stroke-width="1" stroke-dasharray="3 2"/>
      <circle cx="24" cy="60" r="8" fill="#2F5D8C"/><circle cx="46" cy="62" r="7.5" fill="#B85233"/>
      <circle cx="78" cy="60" r="8" fill="#2F5D8C"/><circle cx="100" cy="62" r="7.5" fill="#B85233"/>
      <text x="61" y="12" text-anchor="middle" font-family="Lexend, sans-serif" font-size="8" font-weight="700" fill="#B85233">DRAFT 1: 4 FIGURES ✗</text>

      <text x="134" y="58" text-anchor="middle" font-family="Lexend, sans-serif" font-size="13" font-weight="700" fill="#4E7A65">&rarr;</text>

      <rect x="148" y="18" width="118" height="72" rx="5" fill="#EAF2EC" stroke="#4E7A65" stroke-width="1.3"/>
      <line x1="207" y1="18" x2="207" y2="90" stroke="#B7CEBF" stroke-width="1" stroke-dasharray="3 2"/>
      <circle cx="176" cy="60" r="9.5" fill="#2F5D8C"/>
      <circle cx="238" cy="62" r="9" fill="#B85233"/>
      <text x="207" y="12" text-anchor="middle" font-family="Lexend, sans-serif" font-size="8" font-weight="700" fill="#4E7A65">FINAL: 1 PIP · 1 KIT ✓</text>
      <text x="176" y="83" text-anchor="middle" font-family="Lexend, sans-serif" font-size="7.5" fill="#2F5D8C">PIP</text>
      <text x="238" y="83" text-anchor="middle" font-family="Lexend, sans-serif" font-size="7.5" fill="#B85233">KIT</text>
    </svg>"""

    stage = """
    <svg width="268" height="108" viewBox="0 0 268 108">
      <rect x="2" y="18" width="264" height="72" rx="6" fill="#FAF6EE" stroke="#2F5D8C" stroke-width="1.4"/>
      <line x1="16" y1="74" x2="252" y2="74" stroke="#8E867A" stroke-width="1.2"/>
      <!-- Pip Left -->
      <circle cx="48" cy="54" r="10" fill="#2F5D8C"/>
      <text x="48" y="37" text-anchor="middle" font-family="Lexend, sans-serif" font-size="8" font-weight="700" fill="#2F5D8C">PIP (LEFT)</text>
      <!-- Ball -->
      <circle cx="116" cy="67" r="6" fill="#EDE4D0" stroke="#232220" stroke-width="1.3"/>
      <!-- Kit Right + brake turn arrow -->
      <circle cx="164" cy="56" r="9.5" fill="#B85233"/>
      <text x="164" y="37" text-anchor="middle" font-family="Lexend, sans-serif" font-size="8" font-weight="700" fill="#B85233">KIT (RIGHT)</text>
      <path d="M 180,62 L 204,62" stroke="#B85233" stroke-width="1.5" stroke-dasharray="3 2"/>
      <path d="M 150,58 Q 134,44 118,52" fill="none" stroke="#4E7A65" stroke-width="1.6"/>
      <polygon points="118,48 111,54 120,56" fill="#4E7A65"/>
      <!-- House Far Right -->
      <polygon points="218,56 234,42 250,56" fill="#232220"/>
      <rect x="222" y="56" width="24" height="18" fill="#232220"/>
      <rect x="230" y="62" width="8" height="12" fill="#F5C76B"/>
      <text x="234" y="36" text-anchor="middle" font-family="Lexend, sans-serif" font-size="7.5" font-weight="700" fill="#534C43">HOUSE</text>
      <text x="134" y="12" text-anchor="middle" font-family="Lexend, sans-serif" font-size="8" font-weight="700" fill="#2F5D8C">LOCKED THEATRICAL STAGE (ALL 15 SPREADS)</text>
    </svg>"""

    dusk = """
    <svg width="268" height="108" viewBox="0 0 268 108">
      <text x="134" y="12" text-anchor="middle" font-family="Lexend, sans-serif" font-size="8" font-weight="700" fill="#2F5D8C">STEADILY DARKENING SKY + 9 CAMERA ANGLES</text>
      <rect x="4"   y="20" width="37" height="58" rx="3" fill="#FAF6EE" stroke="#C8C0B0" stroke-width="1"/>
      <rect x="42"  y="20" width="37" height="58" rx="3" fill="#ECEAE9"/>
      <rect x="80"  y="20" width="37" height="58" rx="3" fill="#DCE2EE"/>
      <rect x="118" y="20" width="37" height="58" rx="3" fill="#C8D3E5"/>
      <rect x="156" y="20" width="37" height="58" rx="3" fill="#AABBD4"/>
      <rect x="194" y="20" width="35" height="58" rx="3" fill="#566A91"/>
      <rect x="230" y="20" width="35" height="58" rx="3" fill="#253352"/>
      <!-- Tiny fireflies on night swatch -->
      <circle cx="242" cy="36" r="2.2" fill="#F2C14E"/>
      <circle cx="254" cy="46" r="2.0" fill="#F2C14E"/>
      <circle cx="246" cy="58" r="1.8" fill="#F2C14E"/>
      <text x="22"  y="93" text-anchor="middle" font-family="Lexend, sans-serif" font-size="7.5" fill="#534C43">Sp 2</text>
      <text x="98"  y="93" text-anchor="middle" font-family="Lexend, sans-serif" font-size="7.5" fill="#534C43">Sp 6</text>
      <text x="174" y="93" text-anchor="middle" font-family="Lexend, sans-serif" font-size="7.5" fill="#534C43">Sp 10</text>
      <text x="247" y="93" text-anchor="middle" font-family="Lexend, sans-serif" font-size="7.5" fill="#534C43">Sp 12–15</text>
    </svg>"""
    return {"cloning": cloning, "stage": stage, "dusk": dusk}


def bfs_step_svg() -> str:
    """Visual icon showing border-seeded outside-in flood fill bouncing off ink walls (Spread 8, p. 16)."""
    return """
    <svg width="206" height="142" viewBox="0 0 206 142">
      <rect x="4" y="4" width="198" height="134" rx="8" fill="#DCE9F5" stroke="#2F5D8C" stroke-width="1.3" stroke-dasharray="4 3"/>
      <!-- Checkerboard hint in corners -->
      <text x="103" y="20" text-anchor="middle" font-family="Lexend, sans-serif" font-size="7.5" font-weight="700" fill="#2F5D8C">FLOOD STOPS AT INK WALLS</text>
      <!-- Tiny simplified house in center with solid cream walls preserved -->
      <polygon points="68,70 103,40 138,70" fill="#FAF6EE" stroke="#232220" stroke-width="2.6" stroke-linejoin="round"/>
      <rect x="76" y="70" width="54" height="42" fill="#FAF6EE" stroke="#232220" stroke-width="2.6"/>
      <rect x="95" y="84" width="16" height="28" rx="6" fill="#F5C76B" stroke="#232220" stroke-width="1.8"/>
      <text x="103" y="64" text-anchor="middle" font-family="Lexend, sans-serif" font-size="6.8" font-weight="700" fill="#4E7A65">SAFE!</text>
      <!-- Inward flood arrows from all 4 borders -->
      <g stroke="#B85233" stroke-width="1.8" stroke-linecap="round">
        <line x1="18" y1="68" x2="54" y2="68"/><polygon points="54,64 62,68 54,72" fill="#B85233"/>
        <line x1="18" y1="92" x2="62" y2="92"/><polygon points="62,88 70,92 62,96" fill="#B85233"/>
        <line x1="188" y1="68" x2="152" y2="68"/><polygon points="152,64 144,68 152,72" fill="#B85233"/>
        <line x1="188" y1="92" x2="144" y2="92"/><polygon points="144,88 136,92 144,96" fill="#B85233"/>
        <line x1="103" y1="132" x2="103" y2="120"/><polygon points="99,120 103,114 107,120" fill="#B85233"/>
      </g>
    </svg>"""
