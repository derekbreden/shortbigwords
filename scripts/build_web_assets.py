#!/usr/bin/env python3
"""
Generate optimized WebP reader assets (panoramic spreads, trimmed 8.5"x8.5"
square single-page views for mobile/solo reading, and thumbnails) for:
  - Book 1 ("It's Getting Dark"): 19 spreads, 34 solo pages, 19 thumbs + 1200x630 OG card
  - Book 2 ("From Here"): 19 spreads, 34 solo pages, 19 thumbs + 1200x630 OG card
  - Companion ("How It Was Made"): 23 spreads, 42 solo pages, 23 thumbs

Usage:
    press-python scripts/build_web_assets.py
"""
import os
import subprocess
import tempfile

from harness_press import (
    OgGlow,
    OgRule,
    OgTextItem,
    WebAssetConfig,
    build_book_web_assets,
    build_og_card,
    find_poppler_tool,
)

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(REPO_ROOT, "docs")
DOWNLOADS = os.path.join(DOCS, "downloads")
BOOK_FONTS = os.path.join(REPO_ROOT, "book-1", "fonts")
OG_PATH = os.path.join(DOCS, "assets", "og-card.jpg")
OG_BOOK2_PATH = os.path.join(DOCS, "assets", "og-card-book-2.jpg")

WEB_CONFIG = WebAssetConfig()

BOOKS = [
    {
        "slug": "book-1",
        "reader_pdf": os.path.join(DOWNLOADS, "Short_Big_Words_Reader_Spreads.pdf"),
        "lulu_pdf": os.path.join(DOWNLOADS, "Short_Big_Words_Lulu_Interior.pdf"),
        "expected_spreads": 19,
        "expected_interior": 32,
        "build_og": "book-1",
    },
    {
        "slug": "book-2",
        "reader_pdf": os.path.join(DOWNLOADS, "Short_Big_Words_Book_2_Reader_Spreads.pdf"),
        "lulu_pdf": os.path.join(DOWNLOADS, "Short_Big_Words_Book_2_Lulu_Interior.pdf"),
        "expected_spreads": 19,
        "expected_interior": 32,
        "build_og": "book-2",
    },
    {
        "slug": "making-of",
        "reader_pdf": os.path.join(DOWNLOADS, "Short_Big_Words_How_It_Was_Made_Reader_Spreads.pdf"),
        "lulu_pdf": os.path.join(DOWNLOADS, "Short_Big_Words_How_It_Was_Made_Lulu_Interior.pdf"),
        "expected_spreads": 23,
        "expected_interior": 40,
        "build_og": None,
    },
]


def _render_og(pdftoppm: str, reader_pdf: str) -> None:
    """Render Book 1's 1200x630 Open Graph card from its 150 DPI front cover PNG."""
    with tempfile.TemporaryDirectory(prefix="sbw_og_") as tmpdir:
        prefix = os.path.join(tmpdir, "cover")
        subprocess.run(
            [pdftoppm, "-png", "-r", str(WEB_CONFIG.reader_dpi), "-f", "1", "-l", "1", reader_pdf, prefix],
            check=True,
        )
        cover_png = os.path.join(
            tmpdir, next(f for f in os.listdir(tmpdir) if f.startswith("cover-") and f.endswith(".png"))
        )
        lx = 72
        build_og_card(
            cover_png,
            OG_PATH,
            gradient_top=(28, 41, 68),
            gradient_bottom=(46, 64, 98),
            glows=(
                OgGlow((740, 60, 1180, 500), (242, 193, 78, 26)),
                OgGlow((80, 420, 260, 600), (242, 193, 78, 16)),
            ),
            glow_blur=45.0,
            book_size=470,
            book_xy=(665, 80),
            shadow_offset=(10, 16),
            shadow_radius=12,
            shadow_blur=22.0,
            shadow_color=(10, 15, 28, 130),
            border_color=(68, 84, 114),
            border_width=1,
            rule=OgRule((lx, 282), (lx + 92, 282), (242, 193, 78), width=3),
            text_items=(
                OgTextItem((lx, 108), "SHORT BIG WORDS  ·  BOOK 1", os.path.join(BOOK_FONTS, "Lexend.ttf"), 18, (242, 193, 78)),
                OgTextItem((lx, 148), "It’s Getting Dark", os.path.join(BOOK_FONTS, "Literata.ttf"), 58, (250, 246, 238)),
                OgTextItem((lx, 224), "by Derek Bredensteiner", os.path.join(BOOK_FONTS, "Literata-Italic.ttf"), 30, (214, 222, 238)),
                OgTextItem((lx, 314), "“I ask to clarify because I don’t", os.path.join(BOOK_FONTS, "Andika-Regular.ttf"), 22, (238, 240, 245)),
                OgTextItem((lx, 350), "assume to know if you intend to imply.”", os.path.join(BOOK_FONTS, "Andika-Regular.ttf"), 22, (238, 240, 245)),
                OgTextItem((lx, 434), "clarify  ·  assume  ·  know  ·  intend  ·  imply", os.path.join(BOOK_FONTS, "Lexend.ttf"), 17, (242, 193, 78)),
                OgTextItem((lx, 506), "Read free online or download the PDF", os.path.join(BOOK_FONTS, "Andika-Regular.ttf"), 22, (192, 204, 226)),
                OgTextItem((lx, 540), "shortbigwords.com", os.path.join(BOOK_FONTS, "Lexend.ttf"), 18, (250, 246, 238)),
            ),
            jpeg_quality=90,
        )
    print(f"Built Open Graph share card: {OG_PATH}")


def _render_og_book2(pdftoppm: str, reader_pdf: str) -> None:
    """Render Book 2's 1200x630 Open Graph card from its 150 DPI front cover PNG."""
    with tempfile.TemporaryDirectory(prefix="sbw_og2_") as tmpdir:
        prefix = os.path.join(tmpdir, "cover")
        subprocess.run(
            [pdftoppm, "-png", "-r", str(WEB_CONFIG.reader_dpi), "-f", "1", "-l", "1", reader_pdf, prefix],
            check=True,
        )
        cover_png = os.path.join(
            tmpdir, next(f for f in os.listdir(tmpdir) if f.startswith("cover-") and f.endswith(".png"))
        )
        lx = 72
        build_og_card(
            cover_png,
            OG_BOOK2_PATH,
            gradient_top=(60, 84, 112),
            gradient_bottom=(78, 105, 134),
            glows=(
                OgGlow((740, 60, 1180, 500), (245, 202, 92, 24)),
                OgGlow((80, 420, 260, 600), (245, 202, 92, 14)),
            ),
            glow_blur=45.0,
            book_size=470,
            book_xy=(665, 80),
            shadow_offset=(10, 16),
            shadow_radius=12,
            shadow_blur=22.0,
            shadow_color=(20, 30, 44, 120),
            border_color=(104, 130, 158),
            border_width=1,
            rule=OgRule((lx, 282), (lx + 92, 282), (245, 202, 92), width=3),
            text_items=(
                OgTextItem((lx, 108), "SHORT BIG WORDS  ·  BOOK 2", os.path.join(BOOK_FONTS, "Lexend.ttf"), 18, (245, 202, 92)),
                OgTextItem((lx, 148), "From Here", os.path.join(BOOK_FONTS, "Literata.ttf"), 58, (250, 246, 238)),
                OgTextItem((lx, 224), "by Derek Bredensteiner", os.path.join(BOOK_FONTS, "Literata-Italic.ttf"), 30, (226, 234, 244)),
                OgTextItem((lx, 314), "“Same place—one view from here isn’t", os.path.join(BOOK_FONTS, "Andika-Regular.ttf"), 22, (244, 246, 250)),
                OgTextItem((lx, 350), "the whole, so I move to see more.”", os.path.join(BOOK_FONTS, "Andika-Regular.ttf"), 22, (244, 246, 250)),
                OgTextItem((lx, 434), "here  ·  see  ·  view  ·  same  ·  whole", os.path.join(BOOK_FONTS, "Lexend.ttf"), 17, (245, 202, 92)),
                OgTextItem((lx, 506), "Read free online or download the PDF", os.path.join(BOOK_FONTS, "Andika-Regular.ttf"), 22, (210, 222, 238)),
                OgTextItem((lx, 540), "shortbigwords.com/book-2.html", os.path.join(BOOK_FONTS, "Lexend.ttf"), 18, (250, 246, 238)),
            ),
            jpeg_quality=90,
        )
    print(f"Built Open Graph share card: {OG_BOOK2_PATH}")


def main() -> None:
    pdftoppm = find_poppler_tool("pdftoppm")
    for spec in BOOKS:
        if not os.path.exists(spec["reader_pdf"]) or not os.path.exists(spec["lulu_pdf"]):
            print(f"Skipping {spec['slug']} (PDFs not built yet)")
            continue
        out_base = os.path.join(DOCS, "assets", spec["slug"])
        summary = build_book_web_assets(
            spec["reader_pdf"],
            spec["lulu_pdf"],
            out_base,
            expected_spreads=spec["expected_spreads"],
            expected_interior=spec["expected_interior"],
            config=WEB_CONFIG,
            pdftoppm=pdftoppm,
        )
        print(
            f"[{spec['slug']}] Built {summary['spreads']} spreads/thumbs + "
            f"{summary['pages']} trimmed 8.5x8.5 single pages."
        )
        if spec["build_og"] == "book-1":
            _render_og(pdftoppm, spec["reader_pdf"])
        elif spec["build_og"] == "book-2":
            _render_og_book2(pdftoppm, spec["reader_pdf"])


if __name__ == "__main__":
    main()
