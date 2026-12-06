#!/usr/bin/env python3
"""
Deterministic YouTube channel branding & Book 1 release packager for
"Short Big Words: It's Getting Dark".

Generates and verifies:
  - film/out/youtube/avatar_800x800.png       (circular-safe Pip & Kit + firefly avatar)
  - film/out/youtube/banner_2560x1440.png     (2560x1440 TV/desktop/mobile safe-zone banner)
  - film/out/youtube/thumbnail_1280x720.jpg   (1280x720 video thumbnail)
  - film/out/youtube/short-big-words-its-getting-dark.srt (synced EN-US closed captions)
  - film/out/youtube/metadata.json            (machine-readable channel & video metadata)
  - film/out/youtube/metadata.txt             (copy-pasteable Studio sheet with chapters)
  - Optional (--browser-mp4): <49 MiB visually lossless bt709 H.264 copy for browser uploaders

Usage:
  video-python film/youtube_package.py
  video-python film/youtube_package.py --browser-mp4 --max-mb 49
  video-python film/youtube_package.py --stage-tmp
  video-python film/youtube_package.py --clean-tmp
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
BOOK1 = REPO / "book-1"
ILLUST = BOOK1 / "illustrations"
FONTS = BOOK1 / "fonts"
OUT = HERE / "out"
AUDIO = OUT / "audio"
YT_OUT = OUT / "youtube"
TMP_STAGE = Path("/private/tmp/sbw-youtube")

CHANNEL_META: dict[str, Any] = {
    "name": "Short Big Words",
    "handle": "@shortbigwords",
    "channel_id": "UCusdxKUUBk616ylo7UF5w6w",
    "channel_url": "https://www.youtube.com/@shortbigwords",
    "description": (
        "Short Big Words is a series of minimalist picture books for young minds "
        "about the small, everyday words that quietly shape how we think and "
        "understand one another.\n\n"
        "Read Book 1 (It's Getting Dark) free online, download the printable PDF, "
        "or order a hardcover copy at https://shortbigwords.com"
    ),
    "links": [
        {"title": "Read Book 1 Free", "url": "https://shortbigwords.com"},
    ],
}

VIDEO_META: dict[str, Any] = {
    "slug": "short-big-words-its-getting-dark",
    "title": "Short Big Words: It's Getting Dark (Book 1 — Animated Picture Book)",
    "url": "https://youtu.be/3zezsMhZOpg",
    "language": "English (United States)",
    "category": "Education",
    "made_for_kids": True,
    "made_for_kids_note": (
        "Set per-video to 'Yes, it's made for kids' for COPPA/YouTube compliance on "
        "animated picture-book read-alouds (keep per-video rather than channel-wide "
        "so adult behind-the-scenes videos can remain 'Not made for kids')."
    ),
    "tags": [
        "short big words",
        "it's getting dark",
        "picture book",
        "children's book",
        "read aloud",
        "animated picture book",
        "clarify",
        "assume",
        "intend",
        "imply",
        "kids philosophy",
        "Derek Bredensteiner",
    ],
}

# Ordered mapping from timing.json scene IDs to YouTube chapter titles.
# Every adjacent chapter gap is enforced >= 10 seconds to satisfy YouTube's chapter parser.
CHAPTER_SPECS: list[tuple[str, str]] = [
    ("s00_cover", "It's Getting Dark"),
    ("s02_catch", "Out Loud vs. Inside Our Heads"),
    ("s03_dark", '"It\'s getting dark."'),
    ("s05_clarify", "Clarify, Assume, Know, Intend, Imply"),
    ("s07_inside", "Did You Intend to Imply...?"),
    ("s11_gate0", '"I just said what I saw."'),
    ("s12_fireflies", "Fireflies!"),
    ("s13_seed", "The Five-Word Sentence"),
    ("s14_chilly", '"Brrr... it\'s getting chilly."'),
]


def fmt_ts(seconds: int) -> str:
    mins, secs = divmod(max(0, int(seconds)), 60)
    return f"{mins}:{secs:02d}"


def build_avatar(dest: Path) -> dict[str, Any]:
    src = ILLUST / "cover_front.jpg"
    if not src.exists():
        raise FileNotFoundError(f"Missing source illustration: {src}")
    cover = Image.open(src).convert("RGB")
    cw, ch = cover.size
    # Frame Pip, Kit, and the single golden firefly cleanly inside YouTube's circular crop.
    box = (int(cw * 0.12), int(ch * 0.24), int(cw * 0.88), int(ch * 1.00))
    avatar = cover.crop(box).resize((800, 800), Image.Resampling.LANCZOS)
    assert avatar.size == (800, 800), f"Unexpected avatar size: {avatar.size}"
    avatar.save(dest, optimize=True)
    return {"path": str(dest), "size": list(avatar.size), "bytes": dest.stat().st_size}


def _load_var_font(path: Path, size: int, *, weight_name: str | None = None, axes: list[int] | None = None) -> ImageFont.FreeTypeFont:
    font = ImageFont.truetype(str(path), size)
    if weight_name:
        try:
            font.set_variation_by_name(weight_name)
            return font
        except Exception:
            pass
    if axes:
        try:
            font.set_variation_by_axes(axes)
        except Exception:
            pass
    return font


def build_banner(dest: Path) -> dict[str, Any]:
    src = ILLUST / "sp12_fireflies.jpg"
    if not src.exists():
        raise FileNotFoundError(f"Missing source illustration: {src}")
    sp12 = Image.open(src).convert("RGB")

    w, h = 2560, 1440
    sw, sh = sp12.size
    scale = max(w / sw, h / sh)
    nw, nh = int(round(sw * scale)), int(round(sh * scale))
    bg = sp12.resize((nw, nh), Image.Resampling.LANCZOS)
    left = (nw - w) // 2
    top = max(0, nh - h)
    banner = bg.crop((left, top, left + w, top + h)).convert("RGBA")

    # Soft twilight veil across the center safe band (1546x423 -> x=507..2053, y=508..931)
    # so typography reads cleanly on TV, desktop, and mobile without hiding the fireflies.
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    for y in range(440, 1000):
        dist = abs(y - 720) / 280.0
        alpha = int(140 * max(0.0, 1.0 - dist ** 1.6))
        od.line([(0, y), (w, y)], fill=(14, 21, 37, alpha))
    banner = Image.alpha_composite(banner, overlay).convert("RGB")
    draw = ImageDraw.Draw(banner)

    f_serif = _load_var_font(FONTS / "Literata.ttf", 108, weight_name="Bold", axes=[700, 12])
    f_sans_sm = _load_var_font(FONTS / "Lexend.ttf", 30, axes=[600])
    f_sub = _load_var_font(FONTS / "Literata.ttf", 36)

    eyebrow = "PICTURE BOOKS FOR YOUNG MINDS"
    title = "Short Big Words"
    sub = "Small words that quietly shape how we think  \u00b7  shortbigwords.com"

    safe_x0, safe_x1 = 507, 2053
    safe_y0, safe_y1 = 508, 931

    def center_text(y: int, txt: str, font: ImageFont.FreeTypeFont, fill: tuple[int, int, int]) -> None:
        bb = draw.textbbox((0, 0), txt, font=font)
        tw = bb[2] - bb[0]
        x = (w - tw) // 2
        assert x >= safe_x0 and (x + tw) <= safe_x1, (
            f"Banner text {txt!r} exceeds YouTube mobile-safe horizontal zone ({x}..{x + tw})"
        )
        assert (y + bb[1]) >= safe_y0 and (y + bb[3]) <= safe_y1, (
            f"Banner text {txt!r} exceeds YouTube mobile-safe vertical zone ({y + bb[1]}..{y + bb[3]})"
        )
        draw.text((x, y), txt, font=font, fill=fill)

    center_text(566, eyebrow, f_sans_sm, (242, 193, 78))
    center_text(612, title, f_serif, (250, 246, 238))
    draw.line([(w // 2 - 72, 778), (w // 2 + 72, 778)], fill=(242, 193, 78), width=3)
    center_text(806, sub, f_sub, (226, 234, 246))

    assert banner.size == (2560, 1440), f"Unexpected banner size: {banner.size}"
    banner.save(dest, optimize=True)
    return {"path": str(dest), "size": list(banner.size), "bytes": dest.stat().st_size}


def build_thumbnail(dest: Path) -> dict[str, Any] | None:
    src_1280 = OUT / "thumbnail.jpg"
    src_1920 = OUT / "thumbnail_1920.jpg"
    if src_1280.exists():
        im = Image.open(src_1280).convert("RGB")
        if im.size != (1280, 720):
            im = im.resize((1280, 720), Image.Resampling.LANCZOS)
        im.save(dest, format="JPEG", quality=92, optimize=True)
    elif src_1920.exists():
        im = Image.open(src_1920).convert("RGB").resize((1280, 720), Image.Resampling.LANCZOS)
        im.save(dest, format="JPEG", quality=92, optimize=True)
    else:
        return None
    return {"path": str(dest), "size": [1280, 720], "bytes": dest.stat().st_size}


def compute_chapters(timing_path: Path) -> tuple[list[dict[str, Any]], float]:
    timing = json.loads(timing_path.read_text())
    scene_starts = {s["id"]: float(s["start"]) for s in timing["scenes"]}
    total_dur = float(timing["duration"])

    chapters: list[dict[str, Any]] = []
    prev_sec: int | None = None
    for idx, (scene_id, label) in enumerate(CHAPTER_SPECS):
        if scene_id not in scene_starts:
            raise KeyError(f"Scene {scene_id!r} missing from {timing_path}")
        sec = 0 if idx == 0 else int(round(scene_starts[scene_id]))
        if prev_sec is not None and (sec - prev_sec) < 10:
            # Nudge up to preserve YouTube's strict >=10s chapter minimum while staying on beat.
            sec = prev_sec + 10
        chapters.append({"scene": scene_id, "seconds": sec, "timestamp": fmt_ts(sec), "label": label})
        prev_sec = sec

    # Validate YouTube chapter rules: start at 0:00, >=3 chapters, every chapter >=10s long.
    assert len(chapters) >= 3, "YouTube requires at least 3 chapters"
    assert chapters[0]["seconds"] == 0, "First YouTube chapter must start at 0:00"
    for i in range(1, len(chapters)):
        gap = chapters[i]["seconds"] - chapters[i - 1]["seconds"]
        assert gap >= 10, f"Chapter gap <10s between {chapters[i - 1]} and {chapters[i]}"
    tail_gap = math.floor(total_dur) - chapters[-1]["seconds"]
    assert tail_gap >= 10, f"Final chapter too short ({tail_gap}s)"
    return chapters, total_dur


def build_description(chapters: list[dict[str, Any]]) -> str:
    chapter_lines = "\n".join(f"{c['timestamp']} {c['label']}" for c in chapters)
    return (
        '"I ask to clarify because I don\'t assume to know if you intend to imply."\n\n'
        "Read Book 1 free online, download the printable PDF, or order a hardcover copy at https://shortbigwords.com\n\n"
        "Short Big Words is a picture book series for young minds about the small, everyday words that quietly shape "
        'how we understand each other. In Book 1, "It\'s Getting Dark," two friends playing catch at dusk discover how '
        "easily one simple sentence can mean two different things — and how asking beats assuming.\n\n"
        f"Chapters:\n{chapter_lines}\n\n"
        "Written and illustrated by Derek Bredensteiner\n"
        "https://shortbigwords.com"
    )


def build_browser_mp4(master_mp4: Path, dest_mp4: Path, max_mib: float) -> dict[str, Any]:
    if not master_mp4.exists():
        raise FileNotFoundError(f"Master MP4 not found: {master_mp4}")
    limit_bytes = int(max_mib * 1024 * 1024)
    if master_mp4.stat().st_size <= limit_bytes:
        shutil.copy2(master_mp4, dest_mp4)
        return {"path": str(dest_mp4), "bytes": dest_mp4.stat().st_size, "crf": "copy"}

    chosen_crf: int | None = None
    for crf in (19, 20, 21, 22, 23):
        cmd = [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(master_mp4),
            "-c:v", "libx264", "-preset", "medium", "-crf", str(crf),
            "-pix_fmt", "yuv420p", "-profile:v", "high", "-level:v", "4.1",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
            "-movflags", "+faststart",
            "-c:a", "copy",
            str(dest_mp4),
        ]
        subprocess.run(cmd, check=True)
        size_b = dest_mp4.stat().st_size
        if size_b <= limit_bytes:
            chosen_crf = crf
            break
    if chosen_crf is None:
        raise RuntimeError(f"Could not fit {master_mp4.name} under {max_mib:.1f} MiB even at CRF 23")
    return {"path": str(dest_mp4), "bytes": dest_mp4.stat().st_size, "crf": chosen_crf}


def stage_tmp(files: list[Path]) -> Path:
    if TMP_STAGE.exists():
        shutil.rmtree(TMP_STAGE)
    TMP_STAGE.mkdir(parents=True, exist_ok=True)
    for src in files:
        if src.exists():
            shutil.copy2(src, TMP_STAGE / src.name)
    return TMP_STAGE


def main() -> int:
    ap = argparse.ArgumentParser(description="Build YouTube branding & release package for Book 1.")
    ap.add_argument("--browser-mp4", action="store_true", help="Also encode a <50 MiB bt709 MP4 for browser upload limits.")
    ap.add_argument("--max-mb", type=float, default=49.5, help="Maximum MiB for --browser-mp4 (default: 49.5).")
    ap.add_argument("--stage-tmp", action="store_true", help=f"Copy upload bundle into {TMP_STAGE} for browser uploaders.")
    ap.add_argument("--clean-tmp", action="store_true", help=f"Remove {TMP_STAGE} and exit.")
    args = ap.parse_args()

    if args.clean_tmp:
        if TMP_STAGE.exists():
            shutil.rmtree(TMP_STAGE)
            print(f"Removed {TMP_STAGE}")
        else:
            print(f"Already clean: {TMP_STAGE}")
        return 0

    YT_OUT.mkdir(parents=True, exist_ok=True)
    avatar_info = build_avatar(YT_OUT / "avatar_800x800.png")
    banner_info = build_banner(YT_OUT / "banner_2560x1440.png")
    thumb_info = build_thumbnail(YT_OUT / "thumbnail_1280x720.jpg")

    timing_path = AUDIO / "timing.json"
    chapters: list[dict[str, Any]] = []
    duration_sec = 0.0
    if timing_path.exists():
        chapters, duration_sec = compute_chapters(timing_path)
    else:
        print(f"WARN: {timing_path} not found; run build_voice_clock.py first for synced chapters.", file=sys.stderr)

    description = build_description(chapters) if chapters else ""

    slug = VIDEO_META["slug"]
    srt_src = OUT / f"{slug}.srt"
    srt_dst = YT_OUT / f"{slug}.srt"
    srt_info = None
    if srt_src.exists():
        shutil.copy2(srt_src, srt_dst)
        assert srt_dst.stat().st_size > 100, f"Subtitle file looks empty: {srt_dst}"
        srt_info = {"path": str(srt_dst), "bytes": srt_dst.stat().st_size}

    master_mp4 = OUT / f"{slug}.mp4"
    browser_mp4_info = None
    if args.browser_mp4:
        browser_mp4_info = build_browser_mp4(master_mp4, YT_OUT / f"{slug}-upload.mp4", args.max_mb)

    payload = {
        "channel": CHANNEL_META,
        "video": {
            **VIDEO_META,
            "duration_sec": round(duration_sec, 3),
            "duration_mmss": fmt_ts(int(round(duration_sec))),
            "description": description,
            "chapters": chapters,
            "master_mp4": str(master_mp4) if master_mp4.exists() else None,
            "browser_mp4": browser_mp4_info,
        },
        "assets": {
            "avatar": avatar_info,
            "banner": banner_info,
            "thumbnail": thumb_info,
            "subtitles_srt": srt_info,
        },
    }

    meta_json = YT_OUT / "metadata.json"
    meta_json.write_text(json.dumps(payload, indent=2) + "\n")

    meta_txt = YT_OUT / "metadata.txt"
    meta_txt.write_text(
        f"CHANNEL: {CHANNEL_META['name']} ({CHANNEL_META['handle']})\n"
        f"CHANNEL URL: {CHANNEL_META['channel_url']}\n"
        f"CHANNEL ID: {CHANNEL_META['channel_id']}\n"
        f"LINK: {CHANNEL_META['links'][0]['title']} -> {CHANNEL_META['links'][0]['url']}\n\n"
        f"CHANNEL DESCRIPTION:\n{CHANNEL_META['description']}\n\n"
        f"{'=' * 64}\n\n"
        f"VIDEO TITLE:\n{VIDEO_META['title']}\n\n"
        f"VIDEO URL: {VIDEO_META['url']}\n"
        f"LANGUAGE: {VIDEO_META['language']} | CATEGORY: {VIDEO_META['category']}\n"
        f"AUDIENCE: {'Made for kids' if VIDEO_META['made_for_kids'] else 'Not made for kids'}\n"
        f"TAGS: {', '.join(VIDEO_META['tags'])}\n\n"
        f"VIDEO DESCRIPTION:\n{description}\n"
    )

    print(f"YouTube package ready in {YT_OUT}:")
    print(f"  avatar    : {avatar_info['size'][0]}x{avatar_info['size'][1]} ({avatar_info['bytes'] // 1024} KB)")
    print(f"  banner    : {banner_info['size'][0]}x{banner_info['size'][1]} ({banner_info['bytes'] // 1024} KB)")
    if thumb_info:
        print(f"  thumbnail : {thumb_info['size'][0]}x{thumb_info['size'][1]} ({thumb_info['bytes'] // 1024} KB)")
    if srt_info:
        print(f"  captions  : {srt_dst.name} ({srt_info['bytes']} B)")
    if chapters:
        print(f"  chapters  : {len(chapters)} verified (>=10s spacing, {fmt_ts(int(round(duration_sec)))} total)")
    if browser_mp4_info:
        print(
            f"  upload mp4: {Path(browser_mp4_info['path']).name} "
            f"({browser_mp4_info['bytes'] / (1024 * 1024):.2f} MiB, crf={browser_mp4_info['crf']})"
        )

    if args.stage_tmp:
        to_stage = [YT_OUT / "avatar_800x800.png", YT_OUT / "banner_2560x1440.png"]
        if thumb_info:
            to_stage.append(YT_OUT / "thumbnail_1280x720.jpg")
        if srt_info:
            to_stage.append(srt_dst)
        if browser_mp4_info:
            to_stage.append(Path(browser_mp4_info["path"]))
        elif master_mp4.exists():
            to_stage.append(master_mp4)
        staged = stage_tmp(to_stage)
        print(f"  staged tmp: {staged}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
