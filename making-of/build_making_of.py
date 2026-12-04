#!/usr/bin/env python3
"""
Build the complete illustrated companion book "Short Big Words: How It Was Made"
(40 interior pages, 8.5"x8.5" square twin to Book 1) from one canonical spread
layout into three deliverables in docs/downloads/:

  1. Short_Big_Words_How_It_Was_Made_Reader_Spreads.pdf — 23 pages (trimmed 8.5"x8.5"
                                                          covers/half-title/colophon +
                                                          19 panoramic 17"x8.5" spreads)
  2. Short_Big_Words_How_It_Was_Made_Lulu_Interior.pdf  — 40 single pages @ 8.75"x8.75"
                                                          (0.125" full bleed, zero crop marks,
                                                          Lulu Press POD ready)
  3. Short_Big_Words_How_It_Was_Made_Cover.pdf          — 1-page 19"x10.25" Lulu Press Hardcover
                                                          Casewrap full-wrap cover (0.625" wrap,
                                                          0.25" spine, direct upload)

Usage:
    /opt/homebrew/bin/python3 making-of/build_making_of.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from weasyprint import HTML

from book_helpers import ASSETS, OUT_DIR, cover_blueprint_overlay_svg, font_uri
from spreads_a import (
    build_front_cover_inner,
    build_page_01_inner,
    build_spreads_part1,
)
from spreads_b import (
    build_back_cover_inner,
    build_page_40_inner,
    build_spreads_part2,
)

os.makedirs(OUT_DIR, exist_ok=True)
READER_PDF = os.path.join(OUT_DIR, "Short_Big_Words_How_It_Was_Made_Reader_Spreads.pdf")
LULU_PDF = os.path.join(OUT_DIR, "Short_Big_Words_How_It_Was_Made_Lulu_Interior.pdf")
COVER_PDF = os.path.join(OUT_DIR, "Short_Big_Words_How_It_Was_Made_Cover.pdf")


def shared_css() -> str:
    return f"""
  @font-face {{
    font-family: 'Andika';
    src: url('{font_uri("Andika-Regular.ttf")}') format('truetype');
    font-weight: 400; font-style: normal;
  }}
  @font-face {{
    font-family: 'Andika';
    src: url('{font_uri("Andika-Bold.ttf")}') format('truetype');
    font-weight: 700; font-style: normal;
  }}
  @font-face {{
    font-family: 'Andika';
    src: url('{font_uri("Andika-Italic.ttf")}') format('truetype');
    font-weight: 400; font-style: italic;
  }}
  @font-face {{
    font-family: 'Literata';
    src: url('{font_uri("Literata.ttf")}') format('truetype');
    font-weight: 400 700; font-style: normal;
  }}
  @font-face {{
    font-family: 'Literata';
    src: url('{font_uri("Literata-Italic.ttf")}') format('truetype');
    font-weight: 400 700; font-style: italic;
  }}
  @font-face {{
    font-family: 'Lexend';
    src: url('{font_uri("Lexend.ttf")}') format('truetype');
    font-weight: 300 700; font-style: normal;
  }}
  @font-face {{
    font-family: 'JetBrains Mono';
    src: url('{font_uri("JetBrainsMono-Regular.ttf")}') format('truetype');
    font-weight: 400; font-style: normal;
  }}
  @font-face {{
    font-family: 'JetBrains Mono';
    src: url('{font_uri("JetBrainsMono-Medium.ttf")}') format('truetype');
    font-weight: 500; font-style: normal;
  }}
  @font-face {{
    font-family: 'JetBrains Mono';
    src: url('{font_uri("JetBrainsMono-Bold.ttf")}') format('truetype');
    font-weight: 700; font-style: normal;
  }}

  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: 'Andika', sans-serif;
    color: #141413;
    background: #FAF6EE;
  }}
  code {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.86em;
    background: rgba(47, 93, 140, 0.09);
    color: #1E3A5C;
    padding: 0.5pt 3pt;
    border-radius: 3pt;
  }}
  .blueprint-spread code {{
    background: rgba(156, 201, 240, 0.16);
    color: #F5CA5C;
  }}

  /* ===== CANONICAL FULL-BLEED CANVASES ===== */
  .single-canvas {{
    position: relative;
    width: 8.75in;
    height: 8.75in;
    overflow: hidden;
  }}
  .spread-canvas {{
    position: relative;
    width: 17.25in;
    height: 8.75in;
    overflow: hidden;
  }}
  .bg-full {{
    position: absolute;
    left: 0; top: 0;
    width: 100%; height: 100%;
    object-fit: cover;
    display: block;
  }}

  /* Live safe zones inside 17.25"x8.75" spread (0.125" bleed + 0.50" outer / 0.625" gutter) */
  .page-box {{
    position: absolute;
    top: 0.60in;
    width: 7.375in;
    height: 7.18in;
    overflow: hidden;
  }}
  .page-box.verso {{ left: 0.625in; }}
  .page-box.recto {{ left: 9.250in; }}

  /* Dedicated Folio Strip inside bottom safe zone (y = 7.96in..8.14in) */
  .folio-bar {{
    position: absolute;
    top: 7.98in;
    font-family: 'Lexend', sans-serif;
    font-size: 7.5pt;
    letter-spacing: 0.16em;
    color: #7A7266;
    z-index: 20;
  }}
  .folio-dark {{ color: #B4C2D8; }}
  .folio-left {{ left: 0.625in; }}
  .folio-right {{ right: 0.625in; text-align: right; }}
  .folio-num {{ font-weight: 600; }}
  .folio-sep {{ margin: 0 5pt; opacity: 0.65; }}

  /* ===== COVER, HALF-TITLE, COLOPHON, BACK COVER ===== */
  .cover-bg {{ background: #172540; }}
  .cover-header {{
    position: absolute;
    top: 0.78in; left: 0.72in; right: 0.72in;
    text-align: center;
    z-index: 10;
  }}
  .cover-eyebrow {{
    font-family: 'Lexend', sans-serif;
    font-size: 10.5pt; font-weight: 500;
    letter-spacing: 0.26em;
    color: #F5CA5C;
    margin-bottom: 8pt;
  }}
  .cover-title {{
    font-family: 'Literata', Georgia, serif;
    font-size: 44pt; font-weight: 700;
    line-height: 1.06;
    color: #FAF6EE;
    letter-spacing: -0.01em;
  }}
  .cover-rule {{
    width: 56pt; height: 1.4pt;
    background: rgba(245, 202, 92, 0.68);
    margin: 12pt auto 10pt auto;
  }}
  .cover-sub {{
    font-family: 'Literata', Georgia, serif;
    font-size: 14.5pt; font-weight: 500;
    color: #DCE8FA;
    margin-bottom: 8pt;
  }}
  .cover-author {{
    font-family: 'Lexend', sans-serif;
    font-size: 9.5pt; letter-spacing: 0.16em;
    color: rgba(250, 246, 238, 0.78);
  }}
  .cover-blueprint-band {{
    position: absolute;
    left: 0.625in; top: 3.10in;
    width: 7.50in; height: 2.25in;
    z-index: 5;
  }}

  .ht-ticks {{
    position: absolute;
    left: 0.685in; top: 0.685in;
    width: 7.38in; height: 7.38in;
  }}
  .half-title-block {{
    position: absolute;
    top: 2.45in; left: 0.90in; right: 0.90in;
    text-align: center;
  }}
  .ht-eyebrow {{
    font-family: 'Lexend', sans-serif;
    font-size: 9.5pt; letter-spacing: 0.26em;
    color: #7A7266; margin-bottom: 10pt;
  }}
  .ht-title {{
    font-family: 'Literata', Georgia, serif;
    font-size: 34pt; font-weight: 700; color: #232220;
  }}
  .ht-rule {{
    width: 50pt; height: 1.5pt; background: #B85233;
    margin: 14pt auto 12pt auto;
  }}
  .ht-sub {{
    font-family: 'Literata', Georgia, serif;
    font-style: italic; font-size: 14.5pt; color: #534C43;
    margin-bottom: 24pt;
  }}

  .colophon-center {{
    position: absolute;
    top: 3.30in; left: 1.0in; right: 1.0in;
    text-align: center;
  }}
  .colophon-emblem {{ margin-bottom: 10pt; }}
  .colophon-series {{
    font-family: 'Lexend', sans-serif;
    font-size: 9.5pt; font-weight: 600;
    letter-spacing: 0.24em; color: #2F5D8C;
    margin-bottom: 5pt;
  }}
  .colophon-sub {{
    font-family: 'Lexend', sans-serif;
    font-size: 8pt; letter-spacing: 0.20em;
    color: #7A7266;
  }}

  .back-cover-bg {{
    background: linear-gradient(180deg, #172540 0%, #29395A 54%, #233352 100%);
  }}
  .back-cover-content {{
    position: absolute;
    top: 1.95in; left: 1.05in; right: 1.05in;
    text-align: center;
  }}
  .back-stats {{
    font-family: 'Lexend', sans-serif;
    font-size: 10.5pt; font-weight: 500;
    letter-spacing: 0.14em; line-height: 1.85;
    color: #F5CA5C;
    margin-bottom: 16pt;
  }}
  .back-rule {{
    width: 62pt; height: 1.3pt;
    background: rgba(245, 202, 92, 0.58);
    margin: 0 auto 20pt auto;
  }}
  .back-quote {{
    font-family: 'Andika', sans-serif;
    font-size: 14.5pt; line-height: 1.55;
    color: #FAF6EE;
  }}
  .back-quote strong {{ color: #F5CA5C; }}
  .back-emblem {{ margin-top: 22pt; }}
  .back-series-mark {{
    position: absolute;
    top: 6.72in; left: 0.90in; right: 0.90in;
    text-align: center;
    font-family: 'Lexend', sans-serif;
    font-size: 8.5pt; letter-spacing: 0.22em;
    color: rgba(250, 246, 238, 0.70);
  }}

  /* ===== TYPOGRAPHY & HEADERS ===== */
  .pg-head {{ margin-bottom: 10pt; }}
  .pg-head-compact {{ margin-bottom: 7pt; }}
  .pg-eyebrow {{
    font-family: 'Lexend', sans-serif;
    font-size: 7.5pt; font-weight: 600;
    letter-spacing: 0.18em;
    color: #2F5D8C;
    margin-bottom: 3pt;
  }}
  .pg-head-dark .pg-eyebrow {{ color: #F5CA5C; }}
  .pg-title {{
    font-family: 'Literata', Georgia, serif;
    font-size: 18.5pt; font-weight: 700;
    line-height: 1.15;
    color: #1C1B19;
  }}
  .pg-head-compact .pg-title {{ font-size: 16.5pt; }}
  .pg-head-dark .pg-title {{ color: #FAF6EE; }}

  .measure-col {{ width: 5.85in; }}
  .prose {{
    font-size: 9.8pt; line-height: 1.48;
    color: #232220;
    margin-bottom: 8pt;
  }}
  .prose-sm {{
    font-size: 9.0pt; line-height: 1.42;
    margin-bottom: 6.5pt;
  }}
  .prose-tight {{ font-weight: 700; color: #2F5D8C; }}
  .prose-dark {{ color: #E4EBF7; }}

  /* ===== HIGH-CONTRAST CODE PANELS (#212F4B, >=7.4:1) ===== */
  .code-panel {{
    background: #212F4B;
    border: 1.1pt solid #35476B;
    border-radius: 8pt;
    overflow: hidden;
    margin-bottom: 7pt;
  }}
  .cp-on-dark {{
    background: #17233B;
    border-color: #465E8A;
  }}
  .cp-header {{
    display: flex; align-items: center;
    padding: 5pt 10pt;
    background: #18233A;
    border-bottom: 0.8pt solid #324468;
  }}
  .cp-dots {{ display: flex; gap: 4pt; margin-right: 8pt; }}
  .cp-dots span {{
    width: 6pt; height: 6pt; border-radius: 50%;
    background: #4C628A; display: inline-block;
  }}
  .cp-title {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 7.5pt; font-weight: 500;
    color: #DCE8FA; flex: 1;
  }}
  .cp-badge {{
    font-family: 'Lexend', sans-serif;
    font-size: 6.8pt; font-weight: 600;
    letter-spacing: 0.10em;
    color: #18233A; background: #F5CA5C;
    padding: 1.5pt 5pt; border-radius: 3pt;
  }}
  .cp-pre {{
    font-family: 'JetBrains Mono', monospace;
    font-weight: 500;
    color: #F5F2EB;
    padding: 8pt 11pt;
    white-space: pre;
    overflow: hidden;
  }}
  .cp-tight .cp-pre {{ padding: 6.5pt 9pt; }}
  .kw {{ color: #F5CA5C; font-weight: 700; }}
  .fn {{ color: #9CC9F0; }}
  .st {{ color: #9CE0BE; }}
  .nu {{ color: #F2A288; }}
  .cm {{ color: #B4C2D8; }}
  .df-rm {{ color: #F7A8A0; }}
  .df-ad {{ color: #9CE0BE; }}

  /* ===== SPREAD 1: PREFACE & TOUR MAP ===== */
  .colophon-foot {{
    position: absolute; bottom: 0; left: 0; right: 0;
    border-top: 0.8pt solid #D9D1C3;
    padding-top: 7pt;
    font-size: 7.8pt; line-height: 1.45; color: #6E675C;
  }}
  .map-top-row {{
    display: flex; align-items: center; gap: 10pt;
    margin-bottom: 6pt;
  }}
  .map-intro {{
    flex: 1; font-size: 8.8pt; line-height: 1.4; color: #4A443B;
  }}
  .map-spot-art {{
    width: 1.72in; height: 1.55in; object-fit: contain;
    display: block; flex-shrink: 0;
  }}
  .tour-list {{ display: flex; flex-direction: column; gap: 5.5pt; }}
  .tour-stop {{
    display: flex; align-items: flex-start; gap: 8pt;
    padding: 5.5pt 8pt;
    background: #F4EFE3;
    border: 0.8pt solid #E1D9C8;
    border-radius: 6pt;
  }}
  .tour-badge {{
    font-family: 'Lexend', sans-serif; font-size: 8pt; font-weight: 700;
    color: #FAF6EE; width: 20pt; height: 20pt; border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    flex-shrink: 0; margin-top: 1pt;
  }}
  .b-blue {{ background: #2F5D8C; }}
  .b-terra {{ background: #B85233; }}
  .b-sage {{ background: #4E7A65; }}
  .tour-body {{ flex: 1; }}
  .tour-head {{
    display: flex; justify-content: space-between; align-items: baseline;
    font-size: 8.8pt; color: #141413; margin-bottom: 1pt;
  }}
  .tour-pp {{
    font-family: 'Lexend', sans-serif; font-size: 7.4pt;
    color: #7A7266; font-weight: 600;
  }}
  .tour-body p {{ font-size: 7.9pt; line-height: 1.32; color: #4C463D; }}

  /* ===== SPREAD 2: TRANSLATORS & 7-LAYER STACK ===== */
  .margin-pull {{
    position: absolute; bottom: 0.05in; left: 0; width: 5.85in;
    padding: 8pt 11pt;
    background: #E8F0F6; border-left: 3pt solid #2F5D8C;
    border-radius: 0 6pt 6pt 0;
  }}
  .pull-tag {{
    font-family: 'Lexend', sans-serif; font-size: 7.2pt; font-weight: 700;
    letter-spacing: 0.14em; color: #2F5D8C; margin-bottom: 2pt;
  }}
  .margin-pull p {{ font-size: 8.7pt; line-height: 1.38; color: #1E334D; }}

  .stack-wrap {{ display: flex; flex-direction: column; gap: 5.5pt; }}
  .stack-tier {{
    display: flex; align-items: flex-start; gap: 8pt;
    padding: 6pt 9pt; border-radius: 6pt;
    background: #F4EFE3; border-left: 3.5pt solid #2F5D8C;
    border-top: 0.7pt solid #E3DCCB; border-right: 0.7pt solid #E3DCCB; border-bottom: 0.7pt solid #E3DCCB;
  }}
  .st-human {{ border-left-color: #4E7A65; background: #EAF2EC; }}
  .st-llm   {{ border-left-color: #B85233; background: #F8EAE4; }}
  .st-code  {{ border-left-color: #2F5D8C; background: #E8F0F6; }}
  .st-eng   {{ border-left-color: #566A91; }}
  .st-pdf   {{ border-left-color: #D49A2A; background: #FBF4E1; }}
  .st-phys  {{ border-left-color: #232220; background: #EFEAE0; }}
  .st-num {{
    font-family: 'Lexend', sans-serif; font-size: 8.5pt; font-weight: 700;
    color: #232220; width: 16pt; text-align: center; flex-shrink: 0; padding-top: 1pt;
  }}
  .st-title {{ font-size: 8.8pt; font-weight: 700; color: #141413; margin-bottom: 1pt; }}
  .st-sub {{
    font-family: 'Lexend', sans-serif; font-size: 7.3pt; font-weight: 500;
    color: #5C554B; margin-left: 5pt;
  }}
  .st-body p {{ font-size: 7.9pt; line-height: 1.32; color: #3D3831; }}

  /* ===== SPREAD 3: TWO CLOCKS & 10 WORKBENCHES ===== */
  .timeline-svg-box {{ margin-bottom: 8pt; }}
  .clock-cols {{ display: flex; gap: 9pt; }}
  .clock-card {{
    flex: 1; padding: 8pt 9pt; border-radius: 7pt;
    border: 0.9pt solid #DCD4C4; background: #F5F0E5;
  }}
  .cc-blue {{ border-top: 3pt solid #2F5D8C; }}
  .cc-terra {{ border-top: 3pt solid #B85233; }}
  .cc-head {{
    font-family: 'Lexend', sans-serif; font-size: 8.3pt; font-weight: 700;
    color: #141413; margin-bottom: 5pt;
  }}
  .clock-card ul {{ list-style: none; display: flex; flex-direction: column; gap: 4.5pt; }}
  .clock-card li {{ font-size: 7.8pt; line-height: 1.33; color: #2D2A26; }}

  .bench-grid {{
    display: flex; flex-wrap: wrap; gap: 6pt;
    margin-top: 4pt; margin-bottom: 8pt;
  }}
  .bench-tile {{
    width: 3.62in; padding: 6.5pt 8pt; border-radius: 6pt;
    background: #F4EFE3; border: 0.8pt solid #DFD7C6;
    border-left-width: 3pt;
  }}
  .bt-blue {{ border-left-color: #2F5D8C; }}
  .bt-terra {{ border-left-color: #B85233; }}
  .bt-sage {{ border-left-color: #4E7A65; }}
  .bt-gold {{ border-left-color: #D49A2A; }}
  .bt-num {{
    font-family: 'Lexend', sans-serif; font-size: 7.2pt; font-weight: 700;
    color: #7A7266; margin-right: 4pt;
  }}
  .bench-tile strong {{ font-size: 8.6pt; color: #141413; }}
  .bench-tile span:last-child {{
    display: block; font-size: 7.7pt; line-height: 1.30; color: #4A443B; margin-top: 2pt;
  }}
  .caption-strip {{
    padding: 6.5pt 9pt; border-radius: 6pt;
    background: #EFE9DC; border: 0.8pt solid #DCD4C4;
    font-size: 8.0pt; line-height: 1.36; color: #3D3831;
  }}

  /* ===== SPREAD 4: WRITER'S ROOM & CAST OF 13 ===== */
  .bakeoff-box {{
    margin-top: 8pt; padding: 9pt 10pt; border-radius: 8pt;
    background: #F3EEE2; border: 0.9pt solid #DAD2C2;
  }}
  .bo-head {{
    font-family: 'Lexend', sans-serif; font-size: 8.3pt; font-weight: 700;
    letter-spacing: 0.08em; color: #2F5D8C; margin-bottom: 3pt;
  }}
  .bo-sub {{ font-weight: 400; color: #6E675C; letter-spacing: 0; margin-left: 4pt; }}
  .bo-note {{ font-size: 7.8pt; line-height: 1.34; color: #4C463D; margin-bottom: 7pt; }}
  .bo-row {{
    display: flex; align-items: center; gap: 7pt;
    margin-bottom: 5pt; font-size: 7.9pt;
  }}
  .bo-row:last-child {{ margin-bottom: 0; }}
  .bo-name {{ width: 3.45in; color: #232220; }}
  .bo-bar-bg {{
    flex: 1; height: 9pt; background: #E3DCCB; border-radius: 4pt; overflow: hidden;
  }}
  .bo-bar {{ height: 100%; border-radius: 4pt; }}
  .bo-score {{
    font-family: 'Lexend', sans-serif; font-size: 7.8pt; font-weight: 700;
    width: 34pt; text-align: right; color: #232220;
  }}
  .bo-win .bo-score {{ color: #4E7A65; }}

  .wave-card {{
    padding: 8pt 10pt; border-radius: 8pt;
    background: #F4EFE3; border: 1pt solid #DFD7C6;
    border-left-width: 3.5pt;
  }}
  .wc-blue {{ border-left-color: #2F5D8C; background: #EDF3F8; }}
  .wc-terra {{ border-left-color: #B85233; background: #F9EFEA; }}
  .wc-sage {{ border-left-color: #4E7A65; background: #EEF5F0; }}
  .wc-top {{
    display: flex; justify-content: space-between; align-items: baseline;
    margin-bottom: 5.5pt;
  }}
  .wc-tag {{
    font-family: 'Lexend', sans-serif; font-size: 8.2pt; font-weight: 700;
    letter-spacing: 0.08em; color: #141413;
  }}
  .wc-meta {{ font-family: 'Lexend', sans-serif; font-size: 7.4pt; color: #6B645A; }}
  .wc-pills {{ display: flex; flex-direction: column; gap: 4.5pt; }}
  .wc-pill {{
    background: #FAF6EE; border: 0.7pt solid #DED6C6;
    border-radius: 5pt; padding: 4.5pt 8pt;
  }}
  .wc-pill strong {{ font-size: 8.3pt; color: #141413; display: block; }}
  .wc-pill span {{ font-size: 7.6pt; line-height: 1.28; color: #4E483F; display: block; }}
  .wave-arrow {{
    text-align: center; font-family: 'Lexend', sans-serif;
    font-size: 7.6pt; font-weight: 600; color: #6E675C;
    padding: 5pt 0;
  }}

  /* ===== SPREAD 5: FRESH CHATS & 3 LOGIC FIXES ===== */
  .fresh-svg-box {{ margin: 6pt 0 8pt 0; }}
  .real-quote-card {{
    padding: 8pt 10pt; border-radius: 7pt;
    background: #212F4B; color: #F5F2EB;
  }}
  .rq-head {{
    font-family: 'Lexend', sans-serif; font-size: 7.0pt; font-weight: 700;
    letter-spacing: 0.10em; color: #F5CA5C; margin-bottom: 4pt;
  }}
  .real-quote-card p {{ font-size: 8.2pt; line-height: 1.40; color: #EBF1FA; }}
  .real-quote-card strong {{ color: #F7A8A0; }}

  .fix-card {{
    padding: 8pt 9pt; border-radius: 7pt;
    background: #F4EFE3; border: 0.9pt solid #DED6C6;
    margin-bottom: 8pt;
  }}
  .fc-title {{
    font-family: 'Literata', Georgia, serif;
    font-size: 10.2pt; font-weight: 700; color: #141413;
    margin-bottom: 5.5pt; display: flex; align-items: baseline; gap: 6pt;
  }}
  .fc-num {{
    font-family: 'Lexend', sans-serif; font-size: 8pt; font-weight: 700;
    color: #FAF6EE; background: #2F5D8C; padding: 1pt 5pt; border-radius: 4pt;
  }}
  .fc-loc {{
    margin-left: auto; font-family: 'Lexend', sans-serif;
    font-size: 7.4pt; font-weight: 500; color: #7A7266;
  }}
  .fc-pair {{ display: flex; gap: 7pt; }}
  .fc-bad, .fc-good {{
    flex: 1; padding: 6pt 7.5pt; border-radius: 5pt;
    font-size: 8.0pt; line-height: 1.34;
  }}
  .fc-bad {{ background: #F8EAE4; border-left: 2.5pt solid #B85233; color: #2D221E; }}
  .fc-good {{ background: #EAF2EC; border-left: 2.5pt solid #4E7A65; color: #1E2C24; }}
  .fc-lbl {{
    display: block; font-family: 'Lexend', sans-serif;
    font-size: 6.9pt; font-weight: 700; letter-spacing: 0.09em; margin-bottom: 2.5pt;
  }}
  .fc-bad .fc-lbl {{ color: #9E3B20; }}
  .fc-good .fc-lbl {{ color: #36634D; }}

  /* ===== SPREAD 6: STAGING & AGE-3 SCIENCE ===== */
  .stage-strips {{ display: flex; flex-direction: column; gap: 9pt; margin-top: 6pt; }}
  .stage-row {{
    display: flex; align-items: center; gap: 10pt;
    padding: 7pt 9pt; border-radius: 7pt;
    background: #F4EFE3; border: 0.8pt solid #DFD7C6;
  }}
  .sr-svg {{ flex-shrink: 0; }}
  .sr-txt strong {{ font-size: 9.0pt; color: #141413; display: block; margin-bottom: 2pt; }}
  .sr-txt p {{ font-size: 8.0pt; line-height: 1.35; color: #3F3A32; }}

  .sci-grid {{ display: flex; flex-wrap: wrap; gap: 8pt; margin-bottom: 10pt; }}
  .sci-card {{
    width: 3.60in; padding: 9pt 10pt; border-radius: 7pt;
    background: #F4EFE3; border: 0.9pt solid #DFD7C6;
    border-top-width: 3pt;
  }}
  .sc-blue {{ border-top-color: #2F5D8C; }}
  .sc-terra {{ border-top-color: #B85233; }}
  .sc-sage {{ border-top-color: #4E7A65; }}
  .sc-gold {{ border-top-color: #D49A2A; }}
  .sci-tag {{
    font-family: 'Lexend', sans-serif; font-size: 7.4pt; font-weight: 700;
    letter-spacing: 0.08em; color: #2F5D8C; margin-bottom: 4pt;
  }}
  .sc-terra .sci-tag {{ color: #B85233; }}
  .sc-sage .sci-tag {{ color: #4E7A65; }}
  .sc-gold .sci-tag {{ color: #9E6910; }}
  .sci-card p {{ font-size: 8.3pt; line-height: 1.40; color: #2A2723; }}
  .stat-pill-bar {{
    display: flex; justify-content: center; align-items: center; gap: 7pt;
    padding: 8pt 10pt; border-radius: 7pt;
    background: #212F4B; color: #F5F2EB;
    font-family: 'Lexend', sans-serif; font-size: 8.2pt;
    margin-bottom: 10pt;
  }}
  .stat-pill-bar strong {{ color: #F5CA5C; }}
  .sp-dot {{ opacity: 0.45; }}
  .grammar-preview-card {{
    padding: 9pt 11pt; border-radius: 8pt;
    background: #F4EFE3; border: 0.9pt solid #DFD7C6;
  }}
  .gp-head {{
    font-family: 'Lexend', sans-serif; font-size: 7.4pt; font-weight: 700;
    letter-spacing: 0.10em; color: #2F5D8C; margin-bottom: 8pt; text-align: center;
  }}
  .gp-pair {{ display: flex; gap: 12pt; align-items: center; }}
  .gp-side {{
    flex: 1; background: #FAF6EE; border: 0.8pt solid #E0D8C8;
    border-radius: 7pt; padding: 9pt 10pt; text-align: center;
  }}
  .gp-bubble {{
    display: inline-block; padding: 7pt 16pt; margin: 12pt 0 14pt 0;
    background: #FDFBF7; border: 2pt solid #2F5D8C; border-radius: 14pt;
    font-family: 'Andika', sans-serif; font-size: 14pt; font-weight: 700; color: #141413;
  }}
  .gp-cloud-box {{
    position: relative; width: 108px; height: 72px; margin: 0 auto 4pt auto;
  }}
  .gp-cloud-icon {{
    position: absolute; left: 50%; top: 48%;
    width: 44px; height: 44px; object-fit: contain;
    margin-left: -22px; margin-top: -22px;
  }}
  .gp-cap {{ font-size: 7.7pt; line-height: 1.32; color: #3F3A32; }}

  /* ===== SPREAD 7: OUTTAKES & RASTER/VECTOR SPLIT ===== */
  .outtake-pair {{ display: flex; gap: 8pt; }}
  .ot-card {{
    flex: 1; background: #F4EFE3; border: 0.9pt solid #DBD3C2;
    border-radius: 6pt; padding: 5pt; overflow: hidden;
  }}
  .ot-img-sq {{
    width: 100%; height: 2.38in; object-fit: contain;
    background: #FAF6EE; border-radius: 4pt; display: block;
  }}
  .ot-img-zoom {{
    width: 100%; height: 1.72in; object-fit: cover;
    border-radius: 4pt; display: block;
  }}
  .ot-cap {{
    font-size: 7.6pt; line-height: 1.30; color: #3D3831; margin-top: 4pt;
  }}
  .ot-bad {{
    font-family: 'Lexend', sans-serif; font-weight: 700; font-size: 7.0pt;
    color: #FAF6EE; background: #B85233; padding: 1pt 4pt; border-radius: 3pt; margin-right: 3pt;
  }}
  .ot-ok {{
    font-family: 'Lexend', sans-serif; font-weight: 700; font-size: 7.0pt;
    color: #FAF6EE; background: #4E7A65; padding: 1pt 4pt; border-radius: 3pt; margin-right: 3pt;
  }}
  .prompt-strip {{
    margin-top: 7pt; padding: 6.5pt 9pt; border-radius: 6pt;
    background: #E8F0F6; border-left: 3pt solid #2F5D8C;
    font-size: 7.8pt; line-height: 1.34; color: #1E334D;
  }}

  .layer-stack {{ display: flex; flex-direction: column; gap: 8pt; margin-top: 6pt; }}
  .ls-row {{
    display: flex; align-items: center; gap: 10pt;
    padding: 6.5pt; border-radius: 7pt;
    background: #F4EFE3; border: 0.9pt solid #DFD7C6;
  }}
  .ls-thumb {{
    width: 3.65in; height: 1.56in; object-fit: cover;
    border-radius: 4pt; border: 0.7pt solid #CFC7B6; flex-shrink: 0; display: block;
  }}
  .ls-icon-box {{
    width: 3.65in; height: 1.05in; flex-shrink: 0;
    background: repeating-conic-gradient(#E6E1D5 0% 25%, #FAF6EE 0% 50%) 50% / 12px 12px;
    border-radius: 4pt; border: 0.7pt solid #CFC7B6;
    display: flex; align-items: center; justify-content: center;
  }}
  .ls-icon-box img {{ max-height: 0.88in; max-width: 1.4in; display: block; }}
  .ls-badge {{
    display: inline-block; font-family: 'Lexend', sans-serif;
    font-size: 7.0pt; font-weight: 700; letter-spacing: 0.06em;
    color: #FAF6EE; padding: 2pt 6pt; border-radius: 4pt; margin-bottom: 4pt;
  }}
  .ls-txt p {{ font-size: 8.1pt; line-height: 1.36; color: #2D2A26; }}

  /* ===== SPREAD 8: FLOOD FILL ===== */
  .bfs-trio {{ display: flex; gap: 8pt; margin-top: 10pt; }}
  .bfs-step {{
    flex: 1; background: #F4EFE3; border: 0.9pt solid #DBD3C2;
    border-radius: 7pt; padding: 6pt 6pt 9pt 6pt; display: flex; flex-direction: column;
  }}
  .bfs-stage {{
    height: 1.38in; border-radius: 5pt;
    display: flex; align-items: center; justify-content: center;
    overflow: hidden; margin-bottom: 6pt;
  }}
  .bfs-blue-bg {{ background: #6482A8; }}
  .bfs-raw-jpg {{ width: 1.08in; height: 1.08in; object-fit: cover; border: 1.2pt solid #B85233; }}
  .bfs-stage-svg {{
    height: 1.38in; display: flex; align-items: center; justify-content: center; margin-bottom: 6pt;
  }}
  .bfs-cloud-bg {{ background: #C8D6E8; }}
  .bfs-cloud-wrap {{ position: relative; width: 156px; height: 108px; }}
  .bfs-cut-icon {{
    position: absolute; left: 50%; top: 47%;
    width: 62px; height: 62px; object-fit: contain;
    margin-left: -31px; margin-top: -31px;
  }}
  .bfs-cap {{ font-size: 7.5pt; line-height: 1.30; color: #3D3831; }}
  .bf-mid {{
    font-family: 'Lexend', sans-serif; font-weight: 700; font-size: 7.0pt;
    color: #FAF6EE; background: #2F5D8C; padding: 1pt 4pt; border-radius: 3pt; margin-right: 3pt;
  }}
  .split-bar-box {{ display: flex; flex-direction: column; gap: 5.5pt; margin-top: 4pt; }}
  .sb-row {{
    padding: 6.5pt 9pt; border-radius: 6pt; font-size: 8.0pt; line-height: 1.36;
  }}
  .sb-ours {{ background: #E8F0F6; border-left: 3pt solid #2F5D8C; color: #1E334D; }}
  .sb-theirs {{ background: #EAF2EC; border-left: 3pt solid #4E7A65; color: #1E2E26; }}

  /* ===== SPREAD 9: ICEBERG & WORKBENCH ===== */
  .iceberg-box {{
    margin-top: 6pt; border-radius: 8pt; overflow: hidden;
    border: 1pt solid #CFC7B6;
  }}
  .ice-above {{ background: #F5F1E6; padding: 9pt 11pt; }}
  .ice-label-top {{
    font-family: 'Lexend', sans-serif; font-size: 7.3pt; font-weight: 700;
    letter-spacing: 0.08em; color: #2F5D8C; margin-bottom: 7pt;
  }}
  .loc-row {{
    display: flex; align-items: center; gap: 7pt;
    margin-bottom: 5pt; font-family: 'JetBrains Mono', monospace; font-size: 7.8pt;
  }}
  .loc-row:last-child {{ margin-bottom: 0; }}
  .loc-f {{ width: 2.15in; color: #232220; }}
  .loc-bar-w {{ flex: 1; height: 9pt; background: #E4DDD0; border-radius: 3pt; overflow: hidden; }}
  .loc-bar {{ height: 100%; border-radius: 3pt; }}
  .lb-blue {{ background: #2F5D8C; }}
  .lb-terra {{ background: #B85233; }}
  .lb-sage {{ background: #4E7A65; }}
  .lb-gold {{ background: #D49A2A; }}
  .loc-n {{ width: 34pt; text-align: right; font-weight: 700; color: #232220; }}
  .ice-waterline {{
    background: #2F5D8C; color: #F5CA5C;
    text-align: center; padding: 4pt 6pt;
    font-family: 'Lexend', sans-serif; font-size: 7.0pt; font-weight: 600;
    letter-spacing: 0.06em;
  }}
  .ice-below {{
    background: #212F4B; padding: 10pt 11pt;
    display: flex; flex-direction: column; gap: 6.5pt;
  }}
  .ice-giant {{
    background: rgba(250, 246, 238, 0.07);
    border-left: 2.5pt solid #9CC9F0;
    padding: 5.5pt 8pt; border-radius: 0 5pt 5pt 0;
    font-size: 7.9pt; line-height: 1.34; color: #DCE8FA;
  }}
  .ice-giant strong {{ color: #F5CA5C; }}

  .wb-grid {{ display: flex; flex-wrap: wrap; gap: 7pt; }}
  .wb-card {{
    width: 3.60in; padding: 7.5pt 8.5pt; border-radius: 7pt;
    background: #F4EFE3; border: 0.9pt solid #DFD7C6;
  }}
  .wb-head {{
    display: flex; align-items: center; gap: 5pt; margin-bottom: 4pt;
    border-bottom: 0.7pt solid #E0D8C8; padding-bottom: 3.5pt;
  }}
  .wb-dot {{ width: 7pt; height: 7pt; border-radius: 50%; flex-shrink: 0; }}
  .d-blue {{ background: #2F5D8C; }}
  .d-terra {{ background: #B85233; }}
  .d-sage {{ background: #4E7A65; }}
  .d-gold {{ background: #D49A2A; }}
  .wb-head strong {{ font-size: 8.5pt; color: #141413; }}
  .wb-head em {{
    margin-left: auto; font-family: 'Lexend', sans-serif;
    font-style: normal; font-size: 6.9pt; color: #7A7266;
  }}
  .wb-ask {{ font-size: 7.7pt; line-height: 1.30; color: #232220; margin-bottom: 3pt; }}
  .wb-do {{ font-size: 7.7pt; line-height: 1.30; color: #4C463D; }}

  /* ===== SPREAD 10: WEASYPRINT 4-UP LIVE GALLERY ===== */
  .compare-badge-box {{
    position: absolute; bottom: 0.08in; left: 0; width: 6.60in;
    display: flex; align-items: center; gap: 7pt;
  }}
  .cb-side {{
    flex: 1; padding: 7.5pt 9pt; border-radius: 6pt;
    background: #F4EFE3; border: 0.9pt solid #DCD4C4;
  }}
  .cb-hi {{ background: #EAF2EC; border-color: #4E7A65; }}
  .cb-side strong {{ display: block; font-size: 8.3pt; color: #141413; margin-bottom: 2pt; }}
  .cb-side span {{ font-size: 7.6pt; line-height: 1.3; color: #4A443B; display: block; }}
  .cb-vs {{
    font-family: 'Literata', Georgia, serif; font-style: italic;
    font-size: 11pt; font-weight: 700; color: #7A7266;
  }}

  .gallery-2x2 {{
    display: flex; flex-wrap: wrap; gap: 8pt; margin-bottom: 8pt;
  }}
  .mini-doc {{
    width: 3.60in; height: 2.76in;
    background: #FFFFFF; border: 1pt solid #CFC7B6;
    border-radius: 6pt; overflow: hidden;
    display: flex; flex-direction: column;
    box-shadow: 0 2pt 6pt rgba(35,34,32,0.07);
  }}
  .md-bar {{
    display: flex; justify-content: space-between;
    padding: 5pt 8pt; font-family: 'Lexend', sans-serif;
    font-size: 7.0pt; font-weight: 600; letter-spacing: 0.08em;
  }}
  .md-pass-route {{
    display: flex; align-items: center; justify-content: space-between;
    padding: 10pt 12pt 6pt 12pt;
  }}
  .mpr-code {{ font-family: 'Lexend', sans-serif; font-size: 16pt; font-weight: 700; color: #141413; }}
  .mpr-city {{ font-size: 7.2pt; color: #6E675C; }}
  .mpr-arrow {{ font-size: 14pt; color: #B85233; font-weight: 700; }}
  .mpr-seat {{ text-align: right; padding: 3pt 7pt; background: #F4EFE3; border-radius: 4pt; }}
  .mpr-lbl {{ font-family: 'Lexend', sans-serif; font-size: 6.5pt; color: #6E675C; }}
  .mpr-val {{ font-family: 'Lexend', sans-serif; font-size: 12pt; font-weight: 700; color: #2F5D8C; }}
  .md-pass-meta {{
    display: flex; justify-content: space-between;
    padding: 5pt 12pt; border-top: 0.7pt dashed #CFC7B6; border-bottom: 0.7pt dashed #CFC7B6;
    background: #FAF8F3;
  }}
  .md-pass-meta span {{ display: block; font-family: 'Lexend', sans-serif; font-size: 6.5pt; color: #7A7266; }}
  .md-pass-meta strong {{ font-family: 'JetBrains Mono', monospace; font-size: 9pt; color: #141413; }}
  .md-pass-stub {{
    flex: 1; display: flex; align-items: center; justify-content: center; padding: 6pt;
  }}

  .md-lab-rows {{
    flex: 1; padding: 9pt 10pt; display: flex; flex-direction: column; justify-content: space-between;
  }}
  .mlr {{
    display: flex; align-items: center; justify-content: space-between;
    font-size: 7.8pt; color: #232220; border-bottom: 0.5pt solid #EDE8DC; padding-bottom: 4pt;
  }}
  .mlr span {{ width: 72pt; }}
  .mlr strong {{ font-family: 'JetBrains Mono', monospace; font-size: 8.2pt; width: 32pt; text-align: right; }}
  .md-foot {{
    margin-top: auto;
    padding: 4.5pt 8pt; background: #F5F1E6; border-top: 0.7pt solid #E5DEC8;
    font-family: 'Lexend', sans-serif; font-size: 6.8pt; color: #6B645A; text-align: center;
  }}

  .inv-tbl {{ width: 100%; border-collapse: collapse; margin: 10pt 0 0 0; }}
  .inv-tbl td {{
    padding: 6.5pt 10pt; font-size: 8.0pt; color: #232220;
    border-bottom: 0.6pt solid #EAE4D7;
  }}
  .inv-tbl .tr {{ text-align: right; font-family: 'JetBrains Mono', monospace; }}
  .inv-tot td {{ background: #F4EFE3; border-top: 1.2pt solid #2F5D8C; border-bottom: none; }}

  .md-mlb-body {{
    flex: 1; display: flex; align-items: center; gap: 6pt; padding: 8pt 8pt;
  }}
  .mlb-stats {{ flex: 1; display: flex; flex-direction: column; gap: 8pt; }}
  .ms-row {{ display: flex; align-items: flex-start; gap: 5pt; }}
  .ms-dot {{ width: 7pt; height: 7pt; border-radius: 50%; margin-top: 3pt; flex-shrink: 0; }}
  .ms-row strong {{ display: block; font-size: 8.0pt; color: #141413; }}
  .ms-row em {{ display: block; font-style: normal; font-family: 'JetBrains Mono', monospace; font-size: 6.9pt; color: #5C554B; }}
  .mlb-zone {{ flex-shrink: 0; }}

  /* ===== SPREAD 11: PILLOW/POPPLER & SVG/TYPE ===== */
  .pp-grid {{ display: flex; flex-wrap: wrap; gap: 8pt; }}
  .pp-card {{
    width: 3.60in; padding: 7.5pt; border-radius: 7pt;
    background: #F4EFE3; border: 0.9pt solid #DFD7C6;
    display: flex; flex-direction: column; gap: 6pt;
  }}
  .pp-og-img {{
    width: 100%; height: 1.62in; object-fit: cover;
    border-radius: 4pt; border: 0.7pt solid #CFC7B6; display: block;
  }}
  .pp-mini-vis {{
    height: 1.62in; border-radius: 4pt; background: #FAF6EE;
    border: 0.7pt solid #DCD4C4;
    display: flex; align-items: center; justify-content: center; gap: 10pt;
  }}
  .mv-box {{
    padding: 8pt 10pt; border-radius: 6pt; background: #E8F0F6;
    border: 1pt solid #2F5D8C; text-align: center;
    font-family: 'Lexend', sans-serif; font-size: 8.5pt; font-weight: 700; color: #2F5D8C;
  }}
  .mv-box em {{ display: block; font-style: normal; font-size: 7.3pt; font-weight: 400; color: #4A443B; }}
  .mv-ok {{ background: #EAF2EC; border-color: #4E7A65; color: #4E7A65; }}
  .mv-arr {{ font-size: 14pt; font-weight: 700; color: #B85233; }}
  .mv-sheet {{
    width: 48pt; height: 60pt; border-radius: 4pt; background: #F8EAE4;
    border: 1.3pt solid #B85233; display: flex; flex-direction: column;
    align-items: center; justify-content: center;
    font-family: 'Lexend', sans-serif; font-size: 9pt; font-weight: 700; color: #B85233;
  }}
  .mv-png {{ background: #FFF7E2; border-color: #D49A2A; color: #9E6910; }}
  .mv-png em {{ font-size: 7pt; font-weight: 500; }}
  .mv-sheet-grid {{
    display: flex; flex-wrap: wrap; padding: 12pt 16pt; gap: 6pt; align-content: center;
  }}
  .mv-sheet-grid span {{
    width: 42pt; height: 32pt; border-radius: 3pt;
    background: linear-gradient(180deg, #D5DCE8 0%, #EFEAE0 100%);
    border: 0.8pt solid #A8B5C8;
  }}
  .pp-txt strong {{ display: block; font-size: 8.3pt; color: #141413; margin-bottom: 2pt; }}
  .pp-txt p {{ font-size: 7.6pt; line-height: 1.32; color: #4A443B; }}

  .svg-demo-card {{
    padding: 8pt; border-radius: 8pt; background: #F4EFE3;
    border: 0.9pt solid #DFD7C6; margin-bottom: 10pt;
  }}
  .sdc-top {{ display: flex; align-items: center; gap: 9pt; }}
  .sdc-code {{ flex: 1; }}
  .sdc-vis {{
    width: 1.85in; text-align: center; flex-shrink: 0;
  }}
  .sdc-lbl {{ font-size: 7.4pt; line-height: 1.3; color: #4C463D; margin-top: 4pt; }}

  .type-scope-card {{
    padding: 10pt; border-radius: 8pt; background: #F4EFE3;
    border: 0.9pt solid #DFD7C6;
  }}
  .ts-eyebrow {{
    font-family: 'Lexend', sans-serif; font-size: 7.6pt; font-weight: 700;
    letter-spacing: 0.12em; color: #2F5D8C; margin-bottom: 8pt;
  }}
  .ts-cols {{ display: flex; gap: 10pt; }}
  .ts-col {{
    flex: 1; padding: 9pt 10pt; border-radius: 7pt;
    background: #FAF6EE; border: 0.9pt solid #DDD5C5;
  }}
  .ts-col-hi {{ border-color: #4E7A65; border-width: 1.4pt; background: #F3F8F5; }}
  .ts-label {{
    font-family: 'Lexend', sans-serif; font-size: 8.0pt; font-weight: 700; color: #232220;
  }}
  .ts-label span {{ display: block; font-weight: 400; font-size: 7.1pt; color: #6E675C; }}
  .ts-glyphs {{
    font-size: 46pt; line-height: 1.18; text-align: center;
    margin: 10pt 0 8pt 0; letter-spacing: 0.08em;
  }}
  .tg-lit {{ font-family: 'Literata', Georgia, serif; color: #534C43; }}
  .tg-and {{ font-family: 'Andika', sans-serif; color: #1F456B; }}
  .ts-col p {{ font-size: 7.9pt; line-height: 1.36; color: #3D3831; }}

  /* ===== SPREAD 12: FULL-SPREAD TWILIGHT BLUEPRINT ===== */
  .blueprint-spread {{
    background-color: #212F4B;
    background-image:
      linear-gradient(rgba(220,232,250,0.06) 1px, transparent 1px),
      linear-gradient(90deg, rgba(220,232,250,0.06) 1px, transparent 1px);
    background-size: 24px 24px;
  }}
  .bp-svg-wrap {{ margin-top: 8pt; }}
  .bp-outputs {{ display: flex; gap: 7pt; margin-top: 8pt; margin-bottom: 8pt; }}
  .bpo-card {{
    flex: 1; padding: 7pt 8pt; border-radius: 6pt;
    background: rgba(245, 242, 235, 0.08);
    border: 0.9pt solid #465E8A;
  }}
  .bpo-card strong {{
    display: block; font-family: 'Lexend', sans-serif;
    font-size: 8.2pt; color: #F5CA5C; margin-bottom: 2pt;
  }}
  .bpo-card span {{ font-size: 7.5pt; line-height: 1.3; color: #DCE8FA; display: block; }}
  .bp-foot-note {{
    padding: 7pt 9pt; border-radius: 6pt;
    background: rgba(156, 224, 190, 0.12);
    border-left: 2.5pt solid #9CE0BE;
    font-size: 8.1pt; line-height: 1.38; color: #E4EBF7;
  }}

  /* ===== SPREAD 13: VISUAL QA & VANISHED CLOUD ===== */
  .qa-svg-wrap {{ margin-top: 10pt; }}
  .vanished-wrap {{
    display: flex; gap: 10pt; align-items: stretch; margin-bottom: 9pt;
  }}
  .vanished-img-box {{
    position: relative; width: 3.60in; height: 3.35in;
    border-radius: 7pt; overflow: hidden;
    border: 1.2pt solid #B85233; flex-shrink: 0;
  }}
  .vanished-img-box img {{
    width: 100%; height: 100%; object-fit: cover; display: block;
  }}
  .vanished-ring {{
    position: absolute; left: 32px; top: 18px;
  }}
  .vanished-tag {{
    position: absolute; left: 16px; top: 144px;
    background: #B85233; color: #FAF6EE;
    font-family: 'Lexend', sans-serif; font-size: 7.5pt; font-weight: 700;
    padding: 2pt 7pt; border-radius: 4pt; letter-spacing: 0.06em;
  }}
  .vanished-explain {{
    flex: 1; padding: 18pt 12pt; border-radius: 7pt;
    background: #F4EFE3; border: 0.9pt solid #DFD7C6;
    font-size: 8.5pt; line-height: 1.46; color: #232220;
  }}

  /* ===== SPREAD 14: HORIZONTAL SPLIT PANORAMIC EXHIBIT ===== */
  .human-top-cards {{ display: flex; flex-direction: column; gap: 6pt; margin-bottom: 8pt; }}
  .hc-mini {{
    padding: 6.5pt 9pt; border-radius: 7pt;
    background: #F4EFE3; border: 0.9pt solid #DFD7C6;
    border-left: 3pt solid #2F5D8C;
  }}
  .hc-tall {{ min-height: 2.32in; border-left-color: #B85233; margin-bottom: 8pt; }}
  .hc-head {{
    display: flex; align-items: center; gap: 6pt;
    font-size: 8.8pt; color: #141413; margin-bottom: 3pt;
  }}
  .hc-num {{
    font-family: 'Lexend', sans-serif; font-size: 7.5pt; font-weight: 700;
    width: 16pt; height: 16pt; border-radius: 50%;
    background: #2F5D8C; color: #FAF6EE;
    display: inline-flex; align-items: center; justify-content: center;
  }}
  .hc-tall .hc-num {{ background: #B85233; }}
  .hc-head em {{ font-size: 7.8pt; color: #6E675C; }}
  .hc-mini p {{ font-size: 8.0pt; line-height: 1.36; color: #3D3831; }}
  .prosody-pills {{
    display: flex; align-items: center; gap: 6pt; margin: 3pt 0 4pt 0;
  }}
  .pp-bad {{
    background: #F8EAE4; border: 0.9pt solid #B85233; color: #7C2B14;
    padding: 2pt 7pt; border-radius: 10pt; font-size: 8.1pt;
  }}
  .pp-ok {{
    background: #EAF2EC; border: 0.9pt solid #4E7A65; color: #204532;
    padding: 2pt 7pt; border-radius: 10pt; font-size: 8.1pt;
  }}
  .pp-arr {{ font-weight: 700; color: #6E675C; }}

  .exhibit-frame {{
    position: absolute; bottom: 0; left: 0; right: 0;
    border-radius: 7pt; overflow: hidden;
    border: 1.2pt solid #CFC7B6;
  }}
  .ef-bad {{ border-color: #B85233; }}
  .ef-ok {{ border-color: #4E7A65; }}
  .ef-bar {{
    padding: 4pt 8pt; font-family: 'Lexend', sans-serif;
    font-size: 7.2pt; font-weight: 600; color: #FAF6EE;
  }}
  .ef-bar-bad {{ background: #B85233; }}
  .ef-bar-ok {{ background: #4E7A65; }}
  .ef-img-wrap {{
    position: relative; width: 100%; height: 3.48in; background: #DCE2EE;
  }}
  .ef-img-wrap img {{
    width: 100%; height: 100%; object-fit: cover; display: block;
  }}
  .ef-overlay {{
    position: absolute; left: 0; top: 0; width: 100%; height: 100%;
  }}

  /* ===== SPREAD 15: FULL-BOOK SWEEP ===== */
  .sp12-stack {{ display: flex; flex-direction: column; gap: 8pt; margin-top: 6pt; }}
  .sp12-card {{
    border-radius: 7pt; overflow: hidden; border: 1pt solid #CFC7B6;
  }}
  .sp12-crop-wrap {{
    width: 100%; height: 2.52in; overflow: hidden; background: #253352;
  }}
  .sp12-crop-img {{
    width: 100%; height: 100%; object-fit: cover; object-position: center 10%; display: block;
  }}
  .audit-tbl {{
    width: 100%; border-collapse: collapse; margin-bottom: 8pt;
    background: #F4EFE3; border: 0.9pt solid #DFD7C6; border-radius: 6pt;
  }}
  .audit-tbl td {{
    padding: 5pt 7.5pt; font-size: 7.9pt; line-height: 1.32;
    border-bottom: 0.6pt solid #E3DCCB; color: #2D2A26;
  }}
  .audit-tbl tr:last-child td {{ border-bottom: none; }}
  .at-sp {{
    width: 0.98in; font-family: 'Lexend', sans-serif;
    font-weight: 700; font-size: 7.7pt; color: #2F5D8C; white-space: nowrap;
  }}

  /* ===== SPREAD 16: WEBSITE ===== */
  .site-showcase {{
    display: flex; align-items: flex-end; gap: 10pt; margin-bottom: 10pt;
  }}
  .ss-desk {{
    flex: 1; border-radius: 7pt; overflow: hidden;
    border: 1pt solid #35476B; background: #1E2A44;
    box-shadow: 0 3pt 10pt rgba(20, 26, 40, 0.14);
  }}
  .ss-chrome {{
    display: flex; align-items: center; gap: 4pt;
    padding: 4.5pt 8pt; background: #151E32;
  }}
  .ss-chrome span {{
    width: 5.5pt; height: 5.5pt; border-radius: 50%; background: #4C628A; display: inline-block;
  }}
  .ss-chrome em {{
    font-style: normal; font-family: 'JetBrains Mono', monospace;
    font-size: 6.8pt; color: #B4C2D8; margin-left: 5pt;
  }}
  .ss-desk img {{ width: 100%; height: auto; display: block; }}
  .ss-mob {{ width: 1.72in; flex-shrink: 0; text-align: center; }}
  .ss-phone-bezel {{
    padding: 5pt; border-radius: 13pt; background: #141B2D;
    border: 1.2pt solid #35476B;
    box-shadow: 0 3pt 10pt rgba(20, 26, 40, 0.18);
  }}
  .ss-phone-bezel img {{
    width: 100%; height: 3.12in; object-fit: cover; border-radius: 8pt; display: block;
  }}
  .ss-mob-cap {{
    font-family: 'Lexend', sans-serif; font-size: 7.1pt; color: #6E675C; margin-top: 4pt;
  }}
  .pipe-strip {{
    display: flex; align-items: center; justify-content: space-between; gap: 4pt;
    padding: 8pt; border-radius: 7pt;
    background: #F4EFE3; border: 0.9pt solid #DFD7C6;
  }}
  .ps-node {{
    flex: 1; text-align: center; padding: 5pt 4pt; border-radius: 5pt;
    background: #FAF6EE; border: 0.8pt solid #D5CDBB;
  }}
  .ps-ok {{ background: #EAF2EC; border-color: #4E7A65; }}
  .ps-live {{ background: #E8F0F6; border-color: #2F5D8C; }}
  .ps-node strong {{ display: block; font-family: 'Lexend', sans-serif; font-size: 7.4pt; color: #141413; }}
  .ps-node span {{ display: block; font-size: 6.9pt; color: #5C554B; margin-top: 1pt; }}
  .ps-arr {{ font-weight: 700; color: #B85233; font-size: 10pt; }}
  .launch-strip {{
    display: flex; justify-content: space-between;
    padding: 7pt 9pt; border-radius: 6pt;
    background: #EAF2EC; border: 0.9pt solid #4E7A65;
    font-family: 'Lexend', sans-serif; font-size: 7.4pt; font-weight: 600; color: #264B38;
  }}

  /* ===== SPREAD 17: CRAFT & PAIRED LEDGER ===== */
  .tunnel-svg-wrap {{ margin-top: 8pt; }}
  .ledger-cols-head {{
    display: flex; gap: 8pt; margin-bottom: 6pt;
  }}
  .ledger-cols-head span {{
    flex: 1; padding: 4.5pt 8pt; border-radius: 5pt;
    font-family: 'Lexend', sans-serif; font-size: 7.6pt; font-weight: 700;
    letter-spacing: 0.08em; color: #FAF6EE; text-align: center;
  }}
  .lch-h {{ background: #2F5D8C; }}
  .lch-m {{ background: #B85233; }}
  .paired-ledger {{ display: flex; flex-direction: column; gap: 6pt; }}
  .pl-row {{ display: flex; gap: 8pt; }}
  .pl-cell {{
    flex: 1; padding: 6.5pt 8pt; border-radius: 6pt;
    font-size: 7.9pt; line-height: 1.34; color: #2A2723;
  }}
  .pl-cell strong {{ display: block; font-size: 8.3pt; color: #141413; margin-bottom: 1.5pt; }}
  .pl-h {{ background: #EDF3F8; border-left: 2.5pt solid #2F5D8C; }}
  .pl-m {{ background: #F9EFEA; border-left: 2.5pt solid #B85233; }}

  /* ===== SPREAD 18: 3-ZONE HONESTY MAP & 5 HABITS ===== */
  .zone-stack {{ display: flex; flex-direction: column; gap: 8pt; margin-top: 6pt; }}
  .zone-card {{
    padding: 9pt 10pt; border-radius: 7pt;
    background: #F4EFE3; border: 0.9pt solid #DFD7C6;
    border-left-width: 3.5pt;
  }}
  .zc-1 {{ border-left-color: #2F5D8C; background: #EDF3F8; }}
  .zc-2 {{ border-left-color: #4E7A65; background: #EEF5F0; }}
  .zc-3 {{ border-left-color: #B85233; background: #F9EFEA; }}
  .zc-head {{
    display: flex; align-items: center; gap: 6pt; margin-bottom: 4pt;
    font-size: 9.2pt; color: #141413;
  }}
  .zc-badge {{
    font-family: 'Lexend', sans-serif; font-size: 7.0pt; font-weight: 700;
    color: #FAF6EE; padding: 1.5pt 6pt; border-radius: 4pt; letter-spacing: 0.08em;
  }}
  .zone-card p {{ font-size: 8.4pt; line-height: 1.40; color: #2D2A26; }}

  .habits-list {{ display: flex; flex-direction: column; gap: 8pt; margin-top: 4pt; }}
  .habit-item {{
    display: flex; align-items: flex-start; gap: 9pt;
    padding: 8pt 10pt; border-radius: 7pt;
    background: #F4EFE3; border: 0.9pt solid #DFD7C6;
  }}
  .hi-num {{
    font-family: 'Literata', Georgia, serif; font-size: 15pt; font-weight: 700;
    color: #B85233; line-height: 1.0; width: 22pt; flex-shrink: 0;
  }}
  .habit-item strong {{ display: block; font-size: 8.9pt; color: #141413; margin-bottom: 2pt; }}
  .habit-item p {{ font-size: 8.1pt; line-height: 1.36; color: #3F3A32; }}

  /* ===== SPREAD 19: META-COLOPHON & OPEN WORKSHOP ===== */
  .bom-card {{
    margin-top: 10pt; padding: 10pt 11pt; border-radius: 8pt;
    background: #212F4B; color: #F5F2EB;
  }}
  .bom-head {{
    font-family: 'Lexend', sans-serif; font-size: 7.6pt; font-weight: 700;
    letter-spacing: 0.14em; color: #F5CA5C; margin-bottom: 8pt;
  }}
  .bom-grid {{ display: flex; flex-wrap: wrap; gap: 7pt; }}
  .bom-grid div {{
    width: 3.30in; padding: 5.5pt 7.5pt; border-radius: 5pt;
    background: rgba(250, 246, 238, 0.07); border-left: 2pt solid #9CC9F0;
  }}
  .bom-grid span {{
    display: block; font-family: 'Lexend', sans-serif; font-size: 6.9pt;
    color: #B4C2D8; margin-bottom: 1pt;
  }}
  .bom-grid strong {{ display: block; font-size: 8.1pt; color: #FAF6EE; }}

  .closing-art-wrap {{
    text-align: center; margin: 8pt 0 6pt 0;
  }}
  .closing-art-img {{
    width: 5.15in; height: 2.38in; object-fit: contain; display: inline-block;
  }}
  .closing-credits {{
    text-align: center; font-size: 8.1pt; line-height: 1.45; color: #5C554B;
    border-top: 0.7pt solid #DFD7C6; padding-top: 6pt;
  }}
"""


def build_reader_pdf(spreads: list[tuple[str, str]]) -> None:
    pages_html = []

    def wrap_single_trimmed(inner: str) -> str:
        return f"""
        <section class="r-single-page">
          <div class="trim-shift-single">{inner}</div>
        </section>"""

    def wrap_spread_trimmed(inner: str) -> str:
        return f"""
        <section class="r-spread-page">
          <div class="trim-shift-spread">{inner}</div>
          <div class="spine-shadow"></div>
        </section>"""

    pages_html.append(wrap_single_trimmed(build_front_cover_inner()))
    pages_html.append(wrap_single_trimmed(build_page_01_inner()))
    for _, inner in spreads:
        pages_html.append(wrap_spread_trimmed(inner))
    pages_html.append(wrap_single_trimmed(build_page_40_inner()))
    pages_html.append(wrap_single_trimmed(build_back_cover_inner()))

    assert len(pages_html) == 23, f"Expected 23 reader views, got {len(pages_html)}"

    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Short Big Words: How It Was Made — Reader Spreads</title>
<style>
{shared_css()}
  @page single {{ size: 8.5in 8.5in; margin: 0; }}
  @page spread {{ size: 17in 8.5in; margin: 0; }}
  .r-single-page {{
    page: single; position: relative; width: 8.5in; height: 8.5in;
    overflow: hidden; page-break-after: always;
  }}
  .r-spread-page {{
    page: spread; position: relative; width: 17in; height: 8.5in;
    overflow: hidden; page-break-after: always;
  }}
  .r-single-page:last-child, .r-spread-page:last-child {{ page-break-after: auto; }}
  .trim-shift-single {{
    position: absolute; left: -0.125in; top: -0.125in; width: 8.75in; height: 8.75in;
  }}
  .trim-shift-spread {{
    position: absolute; left: -0.125in; top: -0.125in; width: 17.25in; height: 8.75in;
  }}
  .spine-shadow {{
    position: absolute; left: 8.43in; top: 0; width: 0.14in; height: 8.5in;
    background: linear-gradient(90deg, rgba(20,18,15,0) 0%, rgba(20,18,15,0.07) 48%, rgba(20,18,15,0.11) 50%, rgba(20,18,15,0.06) 54%, rgba(20,18,15,0) 100%);
    pointer-events: none; z-index: 30;
  }}
</style>
</head>
<body>{"".join(pages_html)}</body>
</html>"""

    HTML(string=doc, base_url=ROOT).write_pdf(READER_PDF)
    print(f"Wrote {READER_PDF} ({os.path.getsize(READER_PDF) / (1024*1024):.2f} MB) — 23 views")


def build_lulu_interior_pdf(spreads: list[tuple[str, str]]) -> None:
    pages = [f'<section class="lulu-page">{build_page_01_inner()}</section>']
    for _, inner in spreads:
        pages.append(f'<section class="lulu-page"><div class="clip-left">{inner}</div></section>')
        pages.append(f'<section class="lulu-page"><div class="clip-right">{inner}</div></section>')
    pages.append(f'<section class="lulu-page">{build_page_40_inner()}</section>')

    assert len(pages) == 40, f"Expected 40 Lulu interior pages, got {len(pages)}"

    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Short Big Words: How It Was Made — Lulu Press 40pp Interior (8.75x8.75)</title>
<style>
{shared_css()}
  @page {{ size: 8.75in 8.75in; margin: 0; }}
  .lulu-page {{
    position: relative; width: 8.75in; height: 8.75in;
    overflow: hidden; page-break-after: always;
  }}
  .lulu-page:last-child {{ page-break-after: auto; }}
  .clip-left {{ position: absolute; left: 0; top: 0; width: 17.25in; height: 8.75in; }}
  .clip-right {{ position: absolute; left: -8.5in; top: 0; width: 17.25in; height: 8.75in; }}
</style>
</head>
<body>{"".join(pages)}</body>
</html>"""

    HTML(string=doc, base_url=ROOT).write_pdf(LULU_PDF)
    print(f"Wrote {LULU_PDF} ({os.path.getsize(LULU_PDF) / (1024*1024):.2f} MB) — 40 single pages @ 8.75x8.75in")


def build_cover_pdf() -> None:
    """
    Build official 1-page Lulu Press 8.5"x8.5" 40-page Hardcover Casewrap Cover PDF:
      - Total document size: 19.00" x 10.25" (1368 x 738 pts)
      - 0.625" casewrap bleed on all 4 sides, 8.75" x 9.00" Back & Front boards, 0.25" seamless spine
      - Seamlessly extends making_cover_studio_2x.jpg twilight sky + dark meadow across top/bottom/right
        wrap and cosine-feathers smoothly across the spine into the Back Cover twilight-indigo gradient.
    """
    import base64
    import io
    import math
    from PIL import Image

    W, H = 3800, 2050  # 19.00" x 10.25" @ 200 DPI
    # 1. Back Cover + Spine twilight-indigo gradient (#172540 -> #29395A @ 54% -> #233352)
    bg = Image.new("RGB", (W, H))
    bg_px = bg.load()
    c0, c1, c2 = (23, 37, 64), (41, 57, 90), (35, 51, 82)
    mid_y = int(H * 0.54)
    for y in range(H):
        if y <= mid_y:
            t = y / max(1, mid_y)
            col = tuple(int(round(c0[i] * (1 - t) + c1[i] * t)) for i in range(3))
        else:
            t = (y - mid_y) / max(1, H - 1 - mid_y)
            col = tuple(int(round(c1[i] * (1 - t) + c2[i] * t)) for i in range(3))
        for x in range(W):
            bg_px[x, y] = col

    # 2. Full-height seamless Front Cover column (1750 x 2050 = 8.75" x 10.25")
    raw = Image.open(os.path.join(ASSETS, "making_cover_studio_2x.jpg")).convert("RGB")
    front_sq = raw.resize((1750, 1750), Image.Resampling.LANCZOS)

    front_tall = Image.new("RGB", (1750, H))
    front_tall.paste(front_sq, (0, 150))
    # Sample top sky & bottom dark meadow directly from edge strips
    sq_px = front_sq.load()
    top_col = sq_px[875, 4]
    bot_col = sq_px[875, 1745]
    front_tall.paste(Image.new("RGB", (1750, 150), top_col), (0, 0))
    front_tall.paste(Image.new("RGB", (1750, 150), bot_col), (0, 1900))
    ft_px = front_tall.load()
    for dy in range(28):
        t = 0.5 - 0.5 * math.cos(math.pi * (dy / 27.0))
        yt = 150 + dy
        yb = 1899 - dy
        for x in range(1750):
            rt, gt, bt = ft_px[x, yt]
            ft_px[x, yt] = (
                int(round(top_col[0] * (1 - t) + rt * t)),
                int(round(top_col[1] * (1 - t) + gt * t)),
                int(round(top_col[2] * (1 - t) + bt * t)),
            )
            rb, gb, bb = ft_px[x, yb]
            ft_px[x, yb] = (
                int(round(bot_col[0] * (1 - t) + rb * t)),
                int(round(bot_col[1] * (1 - t) + gb * t)),
                int(round(bot_col[2] * (1 - t) + bb * t)),
            )

    # Paste main front board (x = 1925..3675) and mirror rightmost 125px into right wrap (3675..3800)
    bg.paste(front_tall, (1925, 0))
    right_wrap = front_tall.crop((1750 - 125, 0, 1750, H)).transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    bg.paste(right_wrap, (3675, 0))

    # Feather left edge seamlessly across spine (x = 1765..1925) into Back Cover twilight-indigo
    feather_w = 160
    left_mirror = front_tall.crop((0, 0, feather_w, H)).transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    lm_px = left_mirror.load()
    for dx in range(feather_w):
        t = 0.5 - 0.5 * math.cos(math.pi * (dx / float(feather_w - 1)))
        x = 1925 - feather_w + dx
        for y in range(H):
            r0, g0, b0 = bg_px[x, y]
            r1, g1, b1 = lm_px[dx, y]
            bg_px[x, y] = (
                int(round(r0 * (1 - t) + r1 * t)),
                int(round(g0 * (1 - t) + g1 * t)),
                int(round(b0 * (1 - t) + b1 * t)),
            )

    buf = io.BytesIO()
    bg.save(buf, format="JPEG", quality=93, subsampling=0)
    wrap_uri = "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii")

    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Short Big Words: How It Was Made — Lulu Press Hardcover Casewrap Cover (19x10.25)</title>
<style>
{shared_css()}
  @page {{ size: 19in 10.25in; margin: 0; }}
  .lulu-casewrap {{
    position: relative; width: 19in; height: 10.25in;
    overflow: hidden; background: #172540;
  }}
  .cw-bg {{ position: absolute; inset: 0; width: 19in; height: 10.25in; display: block; }}
  .cw-back {{
    position: absolute; left: 0.625in; top: 0.75in; width: 8.75in; height: 8.75in;
  }}
  .cw-back .back-cover-bg {{ background: transparent; }}
  .cw-back .back-series-mark {{ top: 6.38in; }}
  .cw-front {{
    position: absolute; left: 9.625in; top: 0.75in; width: 8.75in; height: 8.75in;
  }}
</style>
</head>
<body>
  <section class="lulu-casewrap">
    <img class="cw-bg" src="{wrap_uri}"/>
    <div class="cw-back">{build_back_cover_inner()}</div>
    <div class="cw-front">
      <div class="single-canvas">
        <div class="cover-header">
          <div class="cover-eyebrow">SHORT BIG WORDS &middot; BEHIND BOOK 1</div>
          <h1 class="cover-title">How It Was Made</h1>
          <div class="cover-rule"></div>
          <div class="cover-sub">A Visual Tour Inside <em>It&rsquo;s Getting Dark</em></div>
          <div class="cover-author">Derek Bredensteiner &middot; Companion Edition</div>
        </div>
        <div class="cover-blueprint-band">
          {cover_blueprint_overlay_svg()}
        </div>
      </div>
    </div>
  </section>
</body>
</html>"""

    HTML(string=doc, base_url=ROOT).write_pdf(COVER_PDF)
    print(f"Wrote {COVER_PDF} ({os.path.getsize(COVER_PDF) / (1024*1024):.2f} MB) — 1-page 19x10.25in Lulu Hardcover Casewrap")


def main() -> None:
    spreads = build_spreads_part1() + build_spreads_part2()
    assert len(spreads) == 19, f"Expected 19 spreads, got {len(spreads)}"
    build_reader_pdf(spreads)
    build_lulu_interior_pdf(spreads)
    build_cover_pdf()


if __name__ == "__main__":
    main()
