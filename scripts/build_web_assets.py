#!/usr/bin/env python3
"""
Generate optimized WebP reader assets (19 panoramic/cover spread views,
34 trimmed 8.5"x8.5" square single-page views for mobile & solo reading,
19 thumbnail previews) and a 1200x630 Open Graph social share card from
the canonical PDFs in docs/downloads/.

Usage:
    python3 scripts/build_web_assets.py
"""
import os
import shutil
import subprocess
import tempfile
from PIL import Image, ImageDraw, ImageFilter, ImageFont

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(REPO_ROOT, "docs")
DOWNLOADS = os.path.join(DOCS, "downloads")
BOOK_FONTS = os.path.join(REPO_ROOT, "book-1", "fonts")

READER_PDF = os.path.join(DOWNLOADS, "Short_Big_Words_Reader_Spreads.pdf")
LULU_PDF = os.path.join(DOWNLOADS, "Short_Big_Words_Lulu_Interior.pdf")

SPREADS_DIR = os.path.join(DOCS, "assets", "book-1", "spreads")
PAGES_DIR = os.path.join(DOCS, "assets", "book-1", "pages")
THUMBS_DIR = os.path.join(DOCS, "assets", "book-1", "thumbs")
OG_PATH = os.path.join(DOCS, "assets", "og-card.jpg")


def find_pdftoppm() -> str:
    for candidate in ("/opt/homebrew/bin/pdftoppm", shutil.which("pdftoppm")):
        if candidate and os.path.exists(candidate):
            return candidate
    raise FileNotFoundError("pdftoppm not found (install poppler)")


def build_spreads_and_thumbs(pdftoppm: str, tmpdir: str) -> None:
    os.makedirs(SPREADS_DIR, exist_ok=True)
    os.makedirs(THUMBS_DIR, exist_ok=True)
    prefix = os.path.join(tmpdir, "spread")
    subprocess.run([pdftoppm, "-png", "-r", "150", READER_PDF, prefix], check=True)

    rendered = sorted(
        f for f in os.listdir(tmpdir) if f.startswith("spread-") and f.endswith(".png")
    )
    if len(rendered) != 19:
        raise RuntimeError(f"Expected 19 reader spread pages, got {len(rendered)}")

    for idx, fname in enumerate(rendered):
        im = Image.open(os.path.join(tmpdir, fname)).convert("RGB")
        w, h = im.size
        is_panoramic = w > h * 1.4
        target_w = 1840 if is_panoramic else 980
        scale = target_w / w
        target_h = int(round(h * scale))
        resized = im.resize((target_w, target_h), Image.Resampling.LANCZOS)
        out_spread = os.path.join(SPREADS_DIR, f"s{idx:02d}.webp")
        resized.save(out_spread, "WEBP", quality=85, method=6)

        thumb_h = 120
        thumb_w = int(round(w * (thumb_h / h)))
        thumb = im.resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)
        out_thumb = os.path.join(THUMBS_DIR, f"t{idx:02d}.webp")
        thumb.save(out_thumb, "WEBP", quality=80, method=6)

    print(f"Built {len(rendered)} spread images + thumbnails.")


def build_single_pages(pdftoppm: str, tmpdir: str) -> None:
    os.makedirs(PAGES_DIR, exist_ok=True)

    # p00 = Front Cover (already exact 8.5x8.5 trim from spreads render 01)
    # p33 = Back Cover (already exact 8.5x8.5 trim from spreads render 19)
    cover_front = Image.open(os.path.join(tmpdir, "spread-01.png")).convert("RGB")
    cover_front.resize((1040, 1040), Image.Resampling.LANCZOS).save(
        os.path.join(PAGES_DIR, "p00.webp"), "WEBP", quality=85, method=6
    )

    cover_back = Image.open(os.path.join(tmpdir, "spread-19.png")).convert("RGB")
    cover_back.resize((1040, 1040), Image.Resampling.LANCZOS).save(
        os.path.join(PAGES_DIR, "p33.webp"), "WEBP", quality=85, method=6
    )

    # Render all 32 full-bleed Lulu pages (8.75"x8.75") and trim exact 0.125" bleed on all 4 sides
    prefix = os.path.join(tmpdir, "lulu")
    subprocess.run([pdftoppm, "-png", "-r", "150", LULU_PDF, prefix], check=True)
    lulu_files = sorted(
        f for f in os.listdir(tmpdir) if f.startswith("lulu-") and f.endswith(".png")
    )
    if len(lulu_files) != 32:
        raise RuntimeError(f"Expected 32 Lulu interior pages, got {len(lulu_files)}")

    for page_num, fname in enumerate(lulu_files, start=1):
        im = Image.open(os.path.join(tmpdir, fname)).convert("RGB")
        w, h = im.size
        bleed_x = int(round(w * (0.125 / 8.75)))
        bleed_y = int(round(h * (0.125 / 8.75)))
        trimmed = im.crop((bleed_x, bleed_y, w - bleed_x, h - bleed_y))
        resized = trimmed.resize((1040, 1040), Image.Resampling.LANCZOS)
        resized.save(
            os.path.join(PAGES_DIR, f"p{page_num:02d}.webp"),
            "WEBP",
            quality=85,
            method=6,
        )

    print("Built 34 trimmed 8.5x8.5 square single-page images (Cover + pp. 1–32 + Back).")


def build_og_card(tmpdir: str) -> None:
    W, H = 1200, 630
    bg = Image.new("RGB", (W, H), (33, 46, 75))
    draw = ImageDraw.Draw(bg)

    # Subtle vertical twilight gradient
    for y in range(H):
        t = y / (H - 1)
        r = int(28 + t * 18)
        g = int(41 + t * 23)
        b = int(68 + t * 30)
        draw.line([(0, y), (W, y)], fill=(r, g, b))

    # Subtle warm ambient firefly glow behind cover
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow)
    gdraw.ellipse((740, 60, 1180, 500), fill=(242, 193, 78, 26))
    gdraw.ellipse((80, 420, 260, 600), fill=(242, 193, 78, 16))
    glow = glow.filter(ImageFilter.GaussianBlur(45))
    bg = Image.alpha_composite(bg.convert("RGBA"), glow).convert("RGB")

    # Place crisp Front Cover framed cleanly on right side with soft shadow
    cover = Image.open(os.path.join(tmpdir, "spread-01.png")).convert("RGB")
    book_size = 470
    cover_res = cover.resize((book_size, book_size), Image.Resampling.LANCZOS)

    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(shadow)
    bx, by = 665, 80
    sdraw.rounded_rectangle(
        (bx + 10, by + 16, bx + book_size + 10, by + book_size + 16),
        radius=12,
        fill=(10, 15, 28, 130),
    )
    shadow = shadow.filter(ImageFilter.GaussianBlur(22))
    bg = Image.alpha_composite(bg.convert("RGBA"), shadow).convert("RGB")
    bg.paste(cover_res, (bx, by))

    # Subtle blended edge border on book cover (matches twilight palette)
    draw = ImageDraw.Draw(bg)
    draw.rectangle(
        (bx, by, bx + book_size - 1, by + book_size - 1),
        outline=(68, 84, 114),
        width=1,
    )

    # Typography on left half
    f_eye = ImageFont.truetype(os.path.join(BOOK_FONTS, "Lexend.ttf"), 18)
    f_title = ImageFont.truetype(os.path.join(BOOK_FONTS, "Literata.ttf"), 58)
    f_sub = ImageFont.truetype(os.path.join(BOOK_FONTS, "Literata-Italic.ttf"), 30)
    f_body = ImageFont.truetype(os.path.join(BOOK_FONTS, "Andika-Regular.ttf"), 22)
    f_words = ImageFont.truetype(os.path.join(BOOK_FONTS, "Lexend.ttf"), 17)

    lx = 72
    draw.text((lx, 108), "SHORT BIG WORDS  ·  BOOK 1", font=f_eye, fill=(242, 193, 78))
    draw.text((lx, 148), "It’s Getting Dark", font=f_title, fill=(250, 246, 238))
    draw.text((lx, 224), "by Derek Bredensteiner", font=f_sub, fill=(214, 222, 238))
    draw.line([(lx, 282), (lx + 92, 282)], fill=(242, 193, 78), width=3)

    quote_lines = [
        "“I ask to clarify because I don’t",
        "assume to know if you intend to imply.”",
    ]
    qy = 314
    for line in quote_lines:
        draw.text((lx, qy), line, font=f_body, fill=(238, 240, 245))
        qy += 36

    draw.text(
        (lx, 434),
        "clarify  ·  assume  ·  know  ·  intend  ·  imply",
        font=f_words,
        fill=(242, 193, 78),
    )
    draw.text((lx, 506), "Read free online or download the PDF", font=f_body, fill=(192, 204, 226))
    draw.text((lx, 540), "shortbigwords.com", font=f_eye, fill=(250, 246, 238))

    bg.save(OG_PATH, "JPEG", quality=90, optimize=True)
    print(f"Built Open Graph share card: {OG_PATH}")


def main() -> None:
    pdftoppm = find_pdftoppm()
    with tempfile.TemporaryDirectory(prefix="sbw_web_") as tmpdir:
        build_spreads_and_thumbs(pdftoppm, tmpdir)
        build_single_pages(pdftoppm, tmpdir)
        build_og_card(tmpdir)


if __name__ == "__main__":
    main()
