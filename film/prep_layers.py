#!/usr/bin/env python3
"""
Prepare cleanly separated animation layers and seamless 16:9 plates for
"Short Big Words: It's Getting Dark" living-stills film.

Reads canonical artwork from ../book-1/illustrations/ (never mutating book-1)
and outputs PNG/JPG assets into film/out/layers/.
"""
import json
import math
import os
from collections import deque
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

ROOT = os.path.dirname(os.path.abspath(__file__))
ILLUS = os.path.normpath(os.path.join(ROOT, "..", "book-1", "illustrations"))
OUT = os.path.join(ROOT, "out", "layers")
os.makedirs(OUT, exist_ok=True)


def save_rgba(arr: np.ndarray, name: str):
    p = os.path.join(OUT, name)
    Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA").save(p)
    return p


def save_rgb(im: Image.Image, name: str, quality: int = 95):
    p = os.path.join(OUT, name)
    if name.lower().endswith(".png"):
        im.save(p)
    else:
        im.save(p, quality=quality, subsampling=0)
    return p


def prep_icon_ball():
    """
    Split icon_ball_high_cut.png (390x324 RGBA) into:
      - icon_ball_only.png     (the cream ball)
      - icon_ball_moon.png     (the crescent moon)
      - icon_ball_dashes.json + icon_ball_dash_00..12.png (13 dashes ordered L->R along arc)
    """
    im = Image.open(os.path.join(ILLUS, "icon_ball_high_cut.png")).convert("RGBA")
    arr = np.array(im)
    alpha = arr[:, :, 3] > 20
    labeled, n = ndimage.label(alpha)
    comps = []
    for cid in range(1, n + 1):
        ys, xs = np.where(labeled == cid)
        area = len(xs)
        if area < 15:
            continue
        comps.append({
            "cid": cid,
            "area": area,
            "cx": float(xs.mean()),
            "cy": float(ys.mean()),
            "bbox": [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())],
        })

    comps.sort(key=lambda c: -c["area"])
    ball_c = comps[0]
    rest = comps[1:]
    moon_candidates = [c for c in rest if c["cy"] < 95 and c["cx"] > 230]
    moon_c = max(moon_candidates, key=lambda c: c["area"])
    dashes = [c for c in rest if c["cid"] != moon_c["cid"]]
    dashes.sort(key=lambda c: c["cx"])

    def mask_layer(cid_list):
        m = np.isin(labeled, cid_list)
        m_dil = ndimage.binary_dilation(m, iterations=1)
        out = np.zeros_like(arr)
        out[m_dil] = arr[m_dil]
        other = (labeled > 0) & (~m)
        out[other] = 0
        return out

    save_rgba(mask_layer([ball_c["cid"]]), "icon_ball_only.png")
    save_rgba(mask_layer([moon_c["cid"]]), "icon_ball_moon.png")
    save_rgba(mask_layer([d["cid"] for d in dashes]), "icon_ball_dashes_all.png")
    dash_meta = []
    for idx, d in enumerate(dashes):
        fn = f"icon_ball_dash_{idx:02d}.png"
        save_rgba(mask_layer([d["cid"]]), fn)
        dash_meta.append({"file": fn, "cx": round(d["cx"], 1), "cy": round(d["cy"], 1), "bbox": d["bbox"]})

    meta = {
        "w": arr.shape[1],
        "h": arr.shape[0],
        "ball": {"cx": round(ball_c["cx"], 1), "cy": round(ball_c["cy"], 1), "bbox": ball_c["bbox"]},
        "moon": {"cx": round(moon_c["cx"], 1), "cy": round(moon_c["cy"], 1), "bbox": moon_c["bbox"]},
        "dashes": dash_meta,
    }
    with open(os.path.join(OUT, "icon_ball_meta.json"), "w") as f:
        json.dump(meta, f, indent=2)
    print(f"icon_ball: ball area={ball_c['area']}, moon area={moon_c['area']}, dashes={len(dashes)}")


def prep_icon_house():
    """
    Split icon_house_door_cut.png (250x273 RGBA) into:
      - icon_house_body.png   (cottage without smoke wisp)
      - icon_house_smoke.png  (detached curly chimney smoke wisp, interior cream hole keyed transparent!)
      - icon_house_glow.png   (pure warm gold alpha-only blurred halo — zero muddy dark fringe!)
    """
    im = Image.open(os.path.join(ILLUS, "icon_house_door_cut.png")).convert("RGBA")
    arr = np.array(im)
    alpha = arr[:, :, 3] > 20
    labeled, n = ndimage.label(alpha)
    areas = [(cid, int((labeled == cid).sum())) for cid in range(1, n + 1)]
    areas.sort(key=lambda x: -x[1])
    body_id = areas[0][0]
    smoke_ids = [cid for cid, a in areas[1:] if a >= 10]

    body = np.zeros_like(arr)
    m_body = ndimage.binary_dilation(labeled == body_id, iterations=1) & (~np.isin(labeled, smoke_ids))
    body[m_body] = arr[m_body]
    save_rgba(body, "icon_house_body.png")

    smoke = np.zeros_like(arr)
    m_smoke = ndimage.binary_dilation(np.isin(labeled, smoke_ids), iterations=1) & (labeled != body_id)
    smoke[m_smoke] = arr[m_smoke]
    # Key out trapped opaque warm-cream paper pixels inside the smoke curl loop!
    sr, sg, sb, sa = smoke[:, :, 0].astype(float), smoke[:, :, 1].astype(float), smoke[:, :, 2].astype(float), smoke[:, :, 3].astype(float)
    sluma = 0.299 * sr + 0.587 * sg + 0.114 * sb
    # Dark ink lines have luma ~35..150; trapped off-cream interior has luma ~215..245
    ink_alpha = np.clip((205.0 - sluma) / 55.0, 0.0, 1.0)
    smoke[:, :, 3] = np.clip(sa * ink_alpha, 0, 255).astype(np.uint8)
    # Uniform warm charcoal RGB on visible smoke strokes so edges stay crisp on any cloud tint
    vis_s = smoke[:, :, 3] > 0
    smoke[vis_s, 0] = np.minimum(smoke[vis_s, 0], 72)
    smoke[vis_s, 1] = np.minimum(smoke[vis_s, 1], 68)
    smoke[vis_s, 2] = np.minimum(smoke[vis_s, 2], 64)
    save_rgba(smoke, "icon_house_smoke.png")

    # Warm golden door & window glow: uniform golden RGB everywhere + blur ONLY the alpha channel!
    r, g, b, a = arr[:, :, 0].astype(int), arr[:, :, 1].astype(int), arr[:, :, 2].astype(int), arr[:, :, 3]
    warm = (a > 128) & (r > 210) & (g > 155) & (b < 140) & ((r - b) > 75)
    alpha_mask = Image.fromarray((warm.astype(np.uint8) * 255), "L").filter(ImageFilter.GaussianBlur(radius=7))
    glow = np.zeros_like(arr)
    glow[:, :, 0] = 255
    glow[:, :, 1] = 216
    glow[:, :, 2] = 108
    glow[:, :, 3] = np.array(alpha_mask)
    save_rgba(glow, "icon_house_glow.png")
    print(f"icon_house: body={areas[0][1]}px, smoke_parts={len(smoke_ids)}, glow_px={int(warm.sum())}")


def prep_icon_sunset():
    """
    Split icon_sunset_cut.png (625x260 RGBA) into:
      - icon_sunset_sky.png     (textured blue sky dome backfilled from real sky above sun, zero horizon remnants)
      - icon_sunset_sun.png     (amber sun + black arch outline, cleanly clipped above horizon)
      - icon_sunset_horizon.png (clean uniform ink horizontal bar, zero amber AA fringe)
    All 3 cropped cleanly at y=[0 .. horiz_y + 4] so zero transparent skirt exists below the horizon bar!
    """
    im = Image.open(os.path.join(ILLUS, "icon_sunset_cut.png")).convert("RGBA")
    arr = np.array(im)
    h, w, _ = arr.shape
    r, g, b, a = arr[:, :, 0].astype(int), arr[:, :, 1].astype(int), arr[:, :, 2].astype(int), arr[:, :, 3]

    # Horizon line sits around y=240
    dark = (a > 128) & (r < 65) & (g < 65) & (b < 65)
    row_dark = dark.sum(axis=1)
    horiz_y = int(np.argmax(row_dark[int(h * 0.80):]) + int(h * 0.80))

    # Sun amber fill + charcoal semicircular ink arch strictly above horizon
    sun_fill = (a > 128) & (r > 180) & (g > 135) & (b < 145) & ((r - b) > 55)
    sun_fill[horiz_y - 2:, :] = False
    near_sun = ndimage.binary_dilation(sun_fill, iterations=12)
    sun_arch = near_sun & dark
    sun_arch[horiz_y - 2:, :] = False
    sun_full = ndimage.binary_closing(sun_fill | sun_arch, iterations=2)
    sun_full[horiz_y - 2:, :] = False

    # Sky layer: backfill sun_erase + bottom dark horizon remnants using REAL textured blue sky
    # cloned smoothly from y=[85..155] directly above (zero flat-color semicircle patch!)
    sky_out = arr.copy()
    sun_erase = ndimage.binary_dilation(sun_full, iterations=5)
    sun_erase[horiz_y:, :] = False

    # Build a clean textured sky dome tile from rows y=80..155 inside the dome
    src_y0, src_y1 = 80, 152
    src_h = src_y1 - src_y0
    sky_mask_pure = (a > 220) & (b > r + 15) & (r > 80) & (r < 148)
    sky_med = np.median(arr[sky_mask_pure, :3], axis=0).astype(np.float32)

    # Erase sun + dark horizon artifacts near y=[horiz_y-5..horiz_y-1]
    hor_remnant = np.zeros((h, w), dtype=bool)
    hor_remnant[horiz_y - 5:horiz_y, :] = (a[horiz_y - 5:horiz_y, :] > 10) & (
        (r[horiz_y - 5:horiz_y, :] < 90) | ((r[horiz_y - 5:horiz_y, :] - b[horiz_y - 5:horiz_y, :]) > 15)
    )
    replace_mask = sun_erase | hor_remnant
    # Soft feather on replace_mask so textured backfill merges invisibly into sky dome
    blend = ndimage.gaussian_filter(replace_mask.astype(np.float32), sigma=1.6)
    blend = np.where(replace_mask, 1.0, blend)
    for y in range(140, horiz_y):
        src_y = src_y0 + ((y - 140) % src_h)
        for x in range(w):
            bv = blend[y, x]
            if bv <= 0.01 or sky_out[y, x, 3] < 10:
                continue
            # Use clean sky pixel directly above (if itself clean blue sky), else median sky + gentle grain
            if sky_mask_pure[src_y, x]:
                patch_rgb = arr[src_y, x, :3].astype(np.float32)
            else:
                patch_rgb = sky_med
            cur_rgb = sky_out[y, x, :3].astype(np.float32)
            sky_out[y, x, :3] = np.clip(cur_rgb * (1.0 - bv) + patch_rgb * bv, 0, 255).astype(np.uint8)
    # Zero alpha below horizon centerline so sky never pokes beneath horizon bar
    sky_out[horiz_y:, :, 3] = 0

    # Sun layer (clean above horizon, crisp ink arch, zero blue sky halo)
    sun_out = np.zeros_like(arr)
    sun_keep = ndimage.binary_dilation(sun_full, iterations=1)
    sun_keep[horiz_y:, :] = False
    sun_out[sun_keep] = arr[sun_keep]
    is_sky_fringe = sun_keep & (~sun_full) & (b > r + 10)
    sun_out[is_sky_fringe, 3] = 0

    # Horizon bar layer: pure uniform ink RGB (35, 34, 32) with smooth alpha derived from pixel darkness
    # (eliminates 100% of amber AA fringe along top center of horizon bar!)
    hor_out = np.zeros_like(arr)
    for y in range(horiz_y - 4, min(h, horiz_y + 5)):
        for x in range(w):
            pa = arr[y, x, 3]
            if pa < 15:
                continue
            pr, pg, pb = float(arr[y, x, 0]), float(arr[y, x, 1]), float(arr[y, x, 2])
            luma = 0.299 * pr + 0.587 * pg + 0.114 * pb
            # Darkness relative to sky/sun: dark bar ink has luma < 75; AA edge up to ~125
            if luma < 128 and (pr - pb) < 40:
                ink_a = np.clip((128.0 - luma) / 70.0, 0.0, 1.0) * (pa / 255.0)
                hor_out[y, x] = [35, 34, 32, int(round(ink_a * 255.0))]

    # Crop ALL 3 sunset layers tightly right below the ink horizon bar so zero 17px transparent skirt exists!
    crop_h = min(h, horiz_y + 5)
    save_rgba(sky_out[:crop_h], "icon_sunset_sky.png")
    save_rgba(sun_out[:crop_h], "icon_sunset_sun.png")
    save_rgba(hor_out[:crop_h], "icon_sunset_horizon.png")
    clip_bottom_pct = round(100.0 * (crop_h - horiz_y) / float(crop_h), 3)
    meta = {
        "w": w,
        "h": crop_h,
        "horiz_y": horiz_y,
        "clip_bottom_pct": clip_bottom_pct,
    }
    with open(os.path.join(OUT, "icon_sunset_meta.json"), "w") as f:
        json.dump(meta, f, indent=2)
    print(f"icon_sunset: cropped {w}x{crop_h}, horiz_y={horiz_y}, clip_bottom_pct={clip_bottom_pct}%, sun_px={int(sun_full.sum())}")


def prep_icon_flashlight():
    """
    Split icon_flashlight_cut.png (571x404 RGBA) into:
      - icon_flashlight_body.png (terracotta torch body + dark rim + SOLID opaque glass lens interior, ZERO stray yellow whiskers!)
      - icon_flashlight_beam.png (warm yellow cone + grass spotlight extending 4px UNDER rim so ZERO seam gap!)
    """
    im = Image.open(os.path.join(ILLUS, "icon_flashlight_cut.png")).convert("RGBA")
    arr = np.array(im)
    h, w, _ = arr.shape
    r, g, b, a = arr[:, :, 0].astype(int), arr[:, :, 1].astype(int), arr[:, :, 2].astype(int), arr[:, :, 3]
    ys, xs = np.indices((h, w))

    # Yellow cone pixels
    yellow = (a > 20) & (r > 210) & (g > 175) & ((g - b) > 45)
    # Non-yellow body pixels strictly in upper-left torch zone
    body_cand = (a > 20) & (~yellow) & (xs < 275) & (ys < 250)
    lbl, n = ndimage.label(body_cand)
    areas = sorted([(int((lbl == i).sum()), i) for i in range(1, n + 1)], reverse=True)
    main_body = (lbl == areas[0][1])

    # Remove tiny 1-2px yellow-tinted whisker pixels poking outside the dark rim on the cone side
    is_whisker = main_body & (r > 185) & (g > 155) & ((g - b) > 25) & (xs > 155)
    main_body = main_body & (~is_whisker)
    # Re-take single largest connected component
    lbl2, n2 = ndimage.label(main_body)
    areas2 = sorted([(int((lbl2 == i).sum()), i) for i in range(1, n2 + 1)], reverse=True)
    main_body = (lbl2 == areas2[0][1])

    # Fill the closed lens oval hole so the flashlight NEVER has a transparent see-through lens!
    filled_body = ndimage.binary_fill_holes(ndimage.binary_closing(main_body, iterations=2))
    body_mask = filled_body | main_body

    body_out = np.zeros_like(arr)
    body_out[body_mask] = arr[body_mask]
    # Ensure full opacity inside the glass lens hole
    lens_hole = filled_body & (~main_body)
    body_out[lens_hole, 3] = 255

    # Beam: full yellow cone + grass spotlight oval, extending 4px UNDER body_mask along the rim!
    grass_zone = (xs > 255) & (ys > 255) & (a > 20)
    beam_core = ndimage.binary_closing(yellow | grass_zone, iterations=3) & (~ndimage.binary_erosion(main_body, iterations=3))
    # Keep beam strictly outside the terracotta handle (exclude xs < 145)
    beam_core = beam_core & (xs >= 145) & (a > 10)
    beam_out = np.zeros_like(arr)
    beam_out[beam_core] = arr[beam_core]

    save_rgba(body_out, "icon_flashlight_body.png")
    save_rgba(beam_out, "icon_flashlight_beam.png")
    print(f"icon_flashlight: body_px={int(body_mask.sum())} (lens_filled={int(lens_hole.sum())}), beam_px={int(beam_core.sum())}")


def _find_clean_cut_cols(arr: np.ndarray, x_start: int, x_end: int, y_band_start: int, y_band_end: int, dark_thresh: float = 95.0) -> list[int]:
    luma = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
    ink_counts = (luma[y_band_start:y_band_end, :] < dark_thresh).sum(axis=0)
    return [x for x in range(x_start, x_end) if ink_counts[x] == 0]


def _hill_y(arr: np.ndarray, x: int, y_min: int = 850, thresh: float = 85.0) -> int:
    luma = 0.299 * arr[y_min:, x, 0] + 0.587 * arr[y_min:, x, 1] + 0.114 * arr[y_min:, x, 2]
    idx = np.where(luma < thresh)[0]
    return (y_min + int(idx[0])) if len(idx) > 0 else 950


def fix_sp10_three_arms(im: Image.Image) -> Image.Image:
    """
    Remove Pip's hallucinated dangling 3rd arm on the back-left of sp10_left_scoop.jpg (1024x1024),
    restoring the smooth sky gradient on the left and continuing Pip's left tunic shoulder contour
    cleanly up to the chin/neck outline (matching Pip's two-armed pose holding the ball!).
    """
    arr = np.array(im.convert("RGB"), dtype=np.float32)
    h, w, _ = arr.shape
    assert (w, h) == (1024, 1024), f"Expected 1024x1024, got {(w, h)}"

    # Smooth quadratic Bezier continuing Pip's left tunic edge from (315.5, 780) -> (320.5, 760) -> (327.0, 745.0)
    # Build lookup x_edge(y) for y in [745..852]
    p0 = np.array([315.5, 780.0])
    p1 = np.array([319.8, 760.0])
    p2 = np.array([327.2, 744.8])
    ts = np.linspace(0.0, 1.0, 400)
    pts = ((1 - ts)[:, None] ** 2) * p0 + (2 * (1 - ts) * ts)[:, None] * p1 + (ts[:, None] ** 2) * p2

    def edge_x_at_y(yv: float) -> float:
        if yv >= 780.0:
            # Existing tunic left edge continues down at slope dx/dy = -0.185
            return 315.5 - (yv - 780.0) * 0.185
        idx = int(np.argmin(np.abs(pts[:, 1] - yv)))
        return float(pts[idx, 0])

    # Sample clean sky profile per row from x=[210..248] (pure sky directly left of the arm)
    rng = np.random.default_rng(1010)
    sky_prof = np.median(arr[:, 210:248, :], axis=1)  # (H, 3)
    sky_noise = rng.normal(0.0, 0.45, size=(h, w, 1)).astype(np.float32)
    tunic_rgb = np.median(arr[790:825, 325:365].reshape(-1, 3), axis=0)

    # 1. Erase dangling back-left arm strictly below Pip's head/chin contour and left of the shoulder curve
    luma = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
    # Find bottom boundary of Pip's head/chin ink for x in [254..332] so we NEVER erase a single chin pixel!
    # Head/chin bottom is above y=745 everywhere except right at the junction x=326..330 (y~745).
    for y in range(744, 854):
        ex = edge_x_at_y(float(y))
        # Below y=782, stay 5px safely in pure sky left of Pip's untouched original tunic AA edge!
        x_max = int(math.floor(ex)) - (5 if y >= 782 else 0)
        for x in range(254, x_max):
            # Guard chin curve at upper-right corner (x in [318..327], y in [744..747])
            if y <= 747 and x >= 318:
                continue
            arr[y, x] = sky_prof[y] + sky_noise[y, x, 0]

    # 2. Erase the small diagonal armpit crease inside Pip's cream tunic (y in [756..776], right of curve)
    for y in range(754, 779):
        ex = edge_x_at_y(float(y))
        for x in range(int(math.ceil(ex)), 334):
            arr[y, x] = tunic_rgb + sky_noise[y, x, 0] * 0.5

    # 3. Draw 4x-supersampled anti-aliased ink stroke seamlessly continuing Pip's left tunic edge up to the chin!
    ss = 4
    stroke_layer = Image.new("RGBA", (w * ss, h * ss), (0, 0, 0, 0))
    dr = ImageDraw.Draw(stroke_layer)
    ink_col = (31, 32, 30, 255)
    r_cap = 1.62 * ss  # ~3.24px stroke width matching Pip's existing tunic edge exact!
    for k in range(len(pts)):
        px = pts[k, 0] * ss
        py = pts[k, 1] * ss
        dr.ellipse([px - r_cap, py - r_cap, px + r_cap, py + r_cap], fill=ink_col)
    stroke_ds = stroke_layer.resize((w, h), Image.Resampling.LANCZOS)

    base_rgba = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
    comp = Image.alpha_composite(base_rgba, stroke_ds).convert("RGB")
    save_rgb(comp, "sp10_left_two_arms.jpg")
    print("Fixed sp10_left_scoop.jpg -> removed extra 3rd arm (saved 1024x1024 sp10_left_two_arms.jpg)")
    return comp


def extend_square_horizontal(
    src_name: str,
    out_name: str,
    target_w: int = 1920,
    target_h: int = 1080,
    mode: str = "gradient",
    flat_rgb=None,
    feather: int = 56,
    grass_spec: dict | None = None,
    src_image: Image.Image | None = None,
):
    """
    Seamlessly extend a 1024x1024 square plate into 1920x1080:
      - mode="flat": flat fill + subtle matched paper grain + cosine feather.
      - mode="gradient": outer edge vertical gradient + matched paper grain + cosine feather.
      - mode="organic_grass": smooth grained sky above meadow + non-mirrored, varied real grass
        patches spliced at ink-free columns with ZERO 24px blade-smearing crossfade!
    """
    im = src_image.convert("RGB") if src_image is not None else Image.open(os.path.join(ILLUS, src_name)).convert("RGB")
    sq = im.resize((target_h, target_h), Image.Resampling.LANCZOS)
    sq_arr = np.array(sq, dtype=np.float32)

    canvas = np.zeros((target_h, target_w, 3), dtype=np.float32)
    x0 = (target_w - target_h) // 2  # 420
    x1 = x0 + target_h               # 1500
    rng = np.random.default_rng(sum(ord(c) for c in src_name) + 17)

    # Measure subtle sky/paper grain std in a clean upper-left strip
    grain_patch = sq_arr[120:260, 40:180]
    grain_std = float(np.std(grain_patch - grain_patch.mean(axis=1, keepdims=True)))
    grain_std = min(2.0, max(0.35, grain_std * 0.85))

    if mode == "flat":
        if flat_rgb is None:
            border = np.concatenate([sq_arr[:, :8, :].reshape(-1, 3), sq_arr[:, -8:, :].reshape(-1, 3)], axis=0)
            flat_rgb = np.median(border, axis=0)
        noise = rng.normal(0.0, grain_std * 0.6, size=(target_h, target_w, 1)).astype(np.float32)
        canvas[:, :, :] = flat_rgb + noise
        canvas[:, x0:x1, :] = sq_arr
        for dx in range(feather):
            t = 0.5 - 0.5 * math.cos(math.pi * dx / float(feather - 1))
            canvas[:, x0 + dx, :] = canvas[:, x0 - 1, :] * (1 - t) + sq_arr[:, dx, :] * t
            canvas[:, x1 - 1 - dx, :] = canvas[:, x1, :] * (1 - t) + sq_arr[:, target_h - 1 - dx, :] * t

    elif mode == "gradient":
        left_prof = np.median(sq_arr[:, 4:18, :], axis=1)
        right_prof = np.median(sq_arr[:, -18:-4, :], axis=1)
        noise = rng.normal(0.0, grain_std * 0.65, size=(target_h, target_w, 1)).astype(np.float32)
        canvas[:, :x0, :] = left_prof[:, None, :] + noise[:, :x0, :]
        canvas[:, x1:, :] = right_prof[:, None, :] + noise[:, x1:, :]
        canvas[:, x0:x1, :] = sq_arr
        for dx in range(feather):
            t = 0.5 - 0.5 * math.cos(math.pi * dx / float(feather - 1))
            canvas[:, x0 + dx, :] = (left_prof + noise[:, x0 + dx, :]) * (1 - t) + sq_arr[:, dx, :] * t
            canvas[:, x1 - 1 - dx, :] = (right_prof + noise[:, x1 - 1 - dx, :]) * (1 - t) + sq_arr[:, target_h - 1 - dx, :] * t

    elif mode == "organic_grass":
        assert grass_spec is not None
        gy = int(grass_spec["gy"])
        # 1. Sky wings with organic paper grain (ZERO 1D flat horizontal banding!)
        left_prof = np.median(sq_arr[:, 6:22, :], axis=1)
        right_prof = np.median(sq_arr[:, -22:-6, :], axis=1)
        sky_noise = rng.normal(0.0, grain_std, size=(target_h, target_w, 1)).astype(np.float32)
        # Smooth sky noise slightly horizontally/vertically like real watercolor paper grain
        sky_noise[:, :, 0] = ndimage.gaussian_filter(sky_noise[:, :, 0], sigma=0.7) * 1.4
        canvas[:, :x0, :] = left_prof[:, None, :] + sky_noise[:, :x0, :]
        canvas[:, x1:, :] = right_prof[:, None, :] + sky_noise[:, x1:, :]

        # 2. Build non-mirrored varied grass wings from explicit clean non-character slices!
        # Each patch spec: (xs, xe, dy_shift) in 1080px square coords, chosen at blade-free columns!
        def assemble_wing(patch_list: list[tuple[int, int, int]], width: int, align_right: bool) -> np.ndarray:
            pieces = []
            for xs, xe, dy in patch_list:
                band = sq_arr[gy:, xs:xe, :].copy()
                if dy != 0:
                    bh, bw, _ = band.shape
                    shifted = np.zeros_like(band)
                    if dy > 0:
                        shifted[:dy, :, :] = band[0:1, :, :]
                        shifted[dy:, :, :] = band[:bh - dy, :, :]
                    else:
                        s = -dy
                        shifted[:bh - s, :, :] = band[s:, :, :]
                        shifted[bh - s:, :, :] = band[-1:, :, :]
                    band = shifted
                pieces.append(band)
            # Splice with ultra-narrow 6px feather strictly across clean ink-free cut columns!
            out = pieces[0]
            for nxt in pieces[1:]:
                ov = min(6, out.shape[1] // 4, nxt.shape[1] // 4)
                if ov > 1:
                    w_t = np.linspace(0.0, 1.0, ov, dtype=np.float32)[None, :, None]
                    seam = out[:, -ov:, :] * (1.0 - w_t) + nxt[:, :ov, :] * w_t
                    out = np.concatenate([out[:, :-ov, :], seam, nxt[:, ov:, :]], axis=1)
                else:
                    out = np.concatenate([out, nxt], axis=1)
            if align_right:
                return out[:, -width:, :]
            return out[:, :width, :]

        l_wing = assemble_wing(grass_spec["left_patches"], x0, align_right=True)
        r_wing = assemble_wing(grass_spec["right_patches"], x0, align_right=False)
        canvas[gy:, :x0, :] = l_wing
        canvas[gy:, x1:, :] = r_wing

        # Smooth vertical blend into sky across top 36px of grass band (pure sky above tallest blade tips)
        for dy in range(36):
            t = 0.5 - 0.5 * math.cos(math.pi * dy / 35.0)
            canvas[gy + dy, :x0, :] = (left_prof[gy + dy] + sky_noise[gy + dy, :x0, :]) * (1 - t) + l_wing[dy] * t
            canvas[gy + dy, x1:, :] = (right_prof[gy + dy] + sky_noise[gy + dy, x1:, :]) * (1 - t) + r_wing[dy] * t

        # Place original 1080x1080 artwork 100% crisp and un-smeared!
        canvas[:, x0:x1, :] = sq_arr

        # Feather ONLY the smooth sky above the grass blades (y < gy + 36), NEVER smearing ink blades!
        sky_feath_y = int(grass_spec.get("sky_feath_y", gy + 24))
        for dx in range(44):
            t = 0.5 - 0.5 * math.cos(math.pi * dx / 43.0)
            canvas[:sky_feath_y, x0 + dx, :] = (
                (left_prof[:sky_feath_y] + sky_noise[:sky_feath_y, x0 + dx, :]) * (1 - t)
                + sq_arr[:sky_feath_y, dx, :] * t
            )
            canvas[:sky_feath_y, x1 - 1 - dx, :] = (
                (right_prof[:sky_feath_y] + sky_noise[:sky_feath_y, x1 - 1 - dx, :]) * (1 - t)
                + sq_arr[:sky_feath_y, target_h - 1 - dx, :] * t
            )
        # Tiny 4px seam kiss right at x0 / x1 in meadow band ONLY (zero blade ghosting!)
        for dx in range(4):
            t = (dx + 1) / 5.0
            canvas[sky_feath_y:, x0 - 4 + dx, :] = (
                canvas[sky_feath_y:, x0 - 4 + dx, :] * (1 - t * 0.35) + sq_arr[sky_feath_y:, 0, :] * (t * 0.35)
            )
            canvas[sky_feath_y:, x1 + dx, :] = (
                canvas[sky_feath_y:, x1 + dx, :] * (t * 0.35 + 0.65) + sq_arr[sky_feath_y:, -1, :] * ((1 - t) * 0.35)
            )

    out_im = Image.fromarray(np.clip(canvas, 0, 255).astype(np.uint8), "RGB")
    save_rgb(out_im, out_name)
    print(f"Extended {src_name} -> {out_name} ({target_w}x{target_h}, mode={mode}, grain_std={grain_std:.2f})")


def prep_sp11_clean_sky():
    """
    Create sp11_no_firefly.jpg: cleanly paints out the single glowing firefly at (85.37%, 85.44%)
    using smooth row-interpolated twilight sky + matched organic paper grain, preserving tall grass tips!
    """
    im = Image.open(os.path.join(ILLUS, "sp11_high_sky.jpg")).convert("RGB")
    arr = np.array(im, dtype=np.float32)
    h, w, _ = arr.shape
    cx, cy = int(w * 0.8537), int(h * 0.8544)
    rx, ry = 66, 56
    x_l = max(0, cx - rx - 10)
    x_r = min(w - 1, cx + rx + 10)
    yy, xx = np.ogrid[:h, :w]
    dist = np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2)
    blend = np.clip((1.0 - dist) * 2.2, 0.0, 1.0)
    blend = 0.5 - 0.5 * np.cos(math.pi * blend)
    rng = np.random.default_rng(1101)
    grain = rng.normal(0.0, 1.75, size=(h, w, 1)).astype(np.float32)

    for y in range(max(0, cy - ry - 2), min(h, cy + ry + 3)):
        col_l = np.median(arr[y, max(0, x_l - 8):x_l + 1, :], axis=0)
        col_r = np.median(arr[y, x_r:min(w, x_r + 9), :], axis=0)
        for x in range(max(0, cx - rx), min(w, cx + rx + 1)):
            bval = blend[y, x]
            if bval <= 0:
                continue
            px = arr[y, x]
            luma = 0.299 * px[0] + 0.587 * px[1] + 0.114 * px[2]
            # Preserve tall dark grass blade tips (y > 86.8%), NOT the firefly at y=85.44%
            if y > int(h * 0.868) and luma < 82:
                continue
            t = (x - (cx - rx)) / float(2 * rx)
            clean = col_l * (1 - t) + col_r * t + grain[y, x, 0]
            arr[y, x] = px * (1 - bval) + clean * bval
    out_im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
    save_rgb(out_im, "sp11_no_firefly.jpg")
    print(f"Prepared sp11_no_firefly.jpg (firefly removed with grain match at {cx},{cy})")


def extract_on_flat_bg(src_name: str, bbox_pct: tuple, bg_rgb: tuple, tol: float = 24.0, keep_largest_only: bool = False):
    """
    Flood-fill outside-in from bbox perimeter on a flat-cream plate to get a crisp RGBA cutout
    and clean backfilled background plate. When keep_largest_only=True, restores all smaller
    detached components (e.g., ground grass tufts) untouched onto the background plate!
    """
    im = Image.open(os.path.join(ILLUS, src_name)).convert("RGB")
    arr = np.array(im, dtype=np.float32)
    h, w, _ = arr.shape
    x0, y0, x1, y1 = int(w * bbox_pct[0]), int(h * bbox_pct[1]), int(w * bbox_pct[2]), int(h * bbox_pct[3])
    crop = arr[y0:y1, x0:x1]
    ch, cw, _ = crop.shape
    bg = np.array(bg_rgb, dtype=np.float32)

    dist = np.sqrt(np.sum((crop - bg) ** 2, axis=2))
    is_bg_cand = dist < tol

    outside = np.zeros((ch, cw), dtype=bool)
    q = deque()
    for x in range(cw):
        for y in (0, ch - 1):
            if is_bg_cand[y, x] and not outside[y, x]:
                outside[y, x] = True
                q.append((y, x))
    for y in range(ch):
        for x in (0, cw - 1):
            if is_bg_cand[y, x] and not outside[y, x]:
                outside[y, x] = True
                q.append((y, x))
    while q:
        cy, cx = q.popleft()
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            ny, nx = cy + dy, cx + dx
            if 0 <= ny < ch and 0 <= nx < cw and not outside[ny, nx] and is_bg_cand[ny, nx]:
                outside[ny, nx] = True
                q.append((ny, nx))

    fg = ~outside
    if keep_largest_only:
        lbl, n = ndimage.label(fg)
        if n > 0:
            best_cid = max(range(1, n + 1), key=lambda c: int((lbl == c).sum()))
            fg = (lbl == best_cid)

    fg_f = ndimage.gaussian_filter(fg.astype(np.float32), sigma=0.6)
    alpha = np.where(fg, 255.0, np.clip(fg_f * 255.0, 0, 255))

    cut_full = np.zeros((h, w, 4), dtype=np.uint8)
    cut_full[y0:y1, x0:x1, :3] = np.clip(crop, 0, 255).astype(np.uint8)
    cut_full[y0:y1, x0:x1, 3] = alpha.astype(np.uint8)

    clean_bg = arr.copy()
    fg_dil = ndimage.binary_dilation(fg, iterations=2)
    clean_bg[y0:y1, x0:x1][fg_dil] = bg
    return cut_full, Image.fromarray(np.clip(clean_bg, 0, 255).astype(np.uint8), "RGB")


def _draw_supersampled_arc(
    w: int,
    h: int,
    arcs: list[tuple[float, float, float, float, float, float, float, tuple]],
    ss: int = 4,
) -> Image.Image:
    """
    Draw crisp anti-aliased round-capped eyelid arcs at `ss`x supersampling and LANCZOS downsample!
    Each tuple: (x0, y0, x1, y1, deg_start, deg_end, width_px, rgba_color)
    """
    hi = Image.new("RGBA", (w * ss, h * ss), (0, 0, 0, 0))
    dr = ImageDraw.Draw(hi)
    for (x0, y0, x1, y1, deg_s, deg_e, stroke_w, col) in arcs:
        cx = 0.5 * (x0 + x1) * ss
        cy = 0.5 * (y0 + y1) * ss
        rx = 0.5 * (x1 - x0) * ss
        ry = 0.5 * (y1 - y0) * ss
        r_cap = 0.5 * stroke_w * ss
        # Sample smooth curve points and stamp circles -> perfect uniform round-capped anti-aliased stroke!
        n_steps = max(48, int(abs(deg_e - deg_s) * 2))
        for k in range(n_steps + 1):
            ang = math.radians(deg_s + (deg_e - deg_s) * (k / float(n_steps)))
            px = cx + rx * math.cos(ang)
            py = cy + ry * math.sin(ang)
            dr.ellipse([px - r_cap, py - r_cap, px + r_cap, py + r_cap], fill=col)
    return hi.resize((w, h), Image.Resampling.LANCZOS)


def prep_tier1_character_layers():
    """
    Forensic-verified Tier-1 Gold character & prop layers:
      1) sp02 airborne Kit hover (full left shoe intact to y=655, ground tuft left planted!)
      2) sp04_left Kit walk & sp04_right Kit + dropped ball (100% connected-component separated:
         full left hand intact, ZERO flying/sliding grass tufts!)
      3) p03_title_play mid-air tossed ball
      4) sp10b Kit 4x-supersampled closed blink + 1-frame half-lid cel sprites (ZERO ghost pupils!)
      5) sp14 Kit 4x-supersampled closed blink + 1-frame half-lid cel sprites (x>=962 covers left eye completely!)
      6) sp14 Pip shiver cutout (ONLY Pip + shiver arcs — horizon, grass, and right breeze curl 100% static!)
    """
    # 1. sp02 airborne Kit: raise y1 to 0.868 (666px) and keep strictly Kit's single connected component!
    kit_cut, sp02_bg = extract_on_flat_bg(
        "sp02_catch.jpg", (0.635, 0.43, 0.855, 0.868), (245, 241, 229), tol=26.0, keep_largest_only=True
    )
    save_rgba(kit_cut, "sp02_kit_airborne.png")
    save_rgb(sp02_bg, "sp02_bg_no_kit.jpg")

    # 2A. sp04_left Kit: single largest connected component keeps left grass tuft planted cleanly!
    kit4l, sp04l_bg = extract_on_flat_bg(
        "sp04_left_step.jpg", (0.35, 0.45, 0.625, 0.90), (247, 243, 231), tol=26.0, keep_largest_only=True
    )
    save_rgba(kit4l, "sp04_left_kit.png")
    save_rgb(sp04l_bg, "sp04_left_bg.jpg")

    # 2B. sp04_right Kit & Ball: unified BFS over (0.28..0.76, 0.40..0.92), pick ONLY cid_kit & cid_ball!
    # Every ground grass tuft & braking droplet stays 100% untouched on sp04_right_bg.jpg!
    im4r = Image.open(os.path.join(ILLUS, "sp04_right_wait.jpg")).convert("RGB")
    arr4r = np.array(im4r, dtype=np.float32)
    h4, w4, _ = arr4r.shape
    x0, y0, x1, y1 = int(w4 * 0.28), int(h4 * 0.40), int(w4 * 0.76), int(h4 * 0.92)
    crop4r = arr4r[y0:y1, x0:x1]
    bg4r = np.array([246, 242, 230], dtype=np.float32)
    is_bg4r = np.sqrt(np.sum((crop4r - bg4r) ** 2, axis=2)) < 26.0
    ch4, cw4 = is_bg4r.shape
    out4r = np.zeros((ch4, cw4), dtype=bool)
    q = deque()
    for x in range(cw4):
        for y in (0, ch4 - 1):
            if is_bg4r[y, x] and not out4r[y, x]:
                out4r[y, x] = True
                q.append((y, x))
    for y in range(ch4):
        for x in (0, cw4 - 1):
            if is_bg4r[y, x] and not out4r[y, x]:
                out4r[y, x] = True
                q.append((y, x))
    while q:
        cy, cx = q.popleft()
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            ny, nx = cy + dy, cx + dx
            if 0 <= ny < ch4 and 0 <= nx < cw4 and not out4r[ny, nx] and is_bg4r[ny, nx]:
                out4r[ny, nx] = True
                q.append((ny, nx))
    lbl4r, n4r = ndimage.label(~out4r)
    c4_sorted = sorted([(int((lbl4r == c).sum()), c) for c in range(1, n4r + 1)], reverse=True)
    m_kit4r = (lbl4r == c4_sorted[0][1])   # Largest component = Kit (full outstretched hand x=403..714!)
    m_ball4r = (lbl4r == c4_sorted[1][1])  # 2nd largest = Ball (x=325..407, ZERO grass blades!)

    def pack_cut(mask_local: np.ndarray) -> np.ndarray:
        mf = ndimage.gaussian_filter(mask_local.astype(np.float32), sigma=0.6)
        al = np.where(mask_local, 255.0, np.clip(mf * 255.0, 0, 255))
        full = np.zeros((h4, w4, 4), dtype=np.uint8)
        full[y0:y1, x0:x1, :3] = np.clip(crop4r, 0, 255).astype(np.uint8)
        full[y0:y1, x0:x1, 3] = al.astype(np.uint8)
        return full

    save_rgba(pack_cut(m_kit4r), "sp04_right_kit.png")
    save_rgba(pack_cut(m_ball4r), "sp04_right_ball.png")
    bg4r_out = arr4r.copy()
    erase_both = ndimage.binary_dilation(m_kit4r | m_ball4r, iterations=2)
    bg4r_out[y0:y1, x0:x1][erase_both] = bg4r
    save_rgb(Image.fromarray(np.clip(bg4r_out, 0, 255).astype(np.uint8), "RGB"), "sp04_right_bg.jpg")
    print(f"sp04_right: Kit={int(m_kit4r.sum())}px, Ball={int(m_ball4r.sum())}px (all {n4r-2} grass tufts kept planted!)")

    # 3. p03_title_play mid-air ball
    ball_p03, p03_bg = extract_on_flat_bg(
        "p03_title_play.jpg", (0.45, 0.625, 0.55, 0.725), (247, 243, 232), tol=24.0, keep_largest_only=True
    )
    save_rgba(ball_p03, "p03_ball.png")
    save_rgb(p03_bg, "p03_bg_no_ball.jpg")

    # 4. sp10b Kit blink cel sprites (4x supersampled anti-aliased eyelids + opaque 1-frame half-lid!)
    sp10r = Image.open(os.path.join(OUT, "sp10_right_16x9.jpg")).convert("RGB")
    r_arr = np.array(sp10r)
    face_rgb = tuple(int(v) for v in np.median(r_arr[760:800, 940:980].reshape(-1, 3), axis=0))

    skin_full = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    skin_half = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    d_full = ImageDraw.Draw(skin_full)
    d_half = ImageDraw.Draw(skin_half)
    closed_arcs = []
    half_arcs = []
    for (xlo, xhi) in [(790, 880), (1040, 1130)]:
        patch = r_arr[760:850, xlo:xhi]
        luma = 0.299 * patch[:, :, 0] + 0.587 * patch[:, :, 1] + 0.114 * patch[:, :, 2]
        ys, xs = np.where(luma < 70)
        if len(xs) > 10:
            ecx = xlo + float(xs.mean())
            ecy = 760 + float(ys.mean())
            rad = max(16, int((xs.max() - xs.min()) * 0.72) + 6)
            # Closed skin cover disc
            d_full.ellipse([ecx - rad, ecy - rad, ecx + rad, ecy + rad], fill=(*face_rgb, 255))
            closed_arcs.append((ecx - 21, ecy - 10, ecx + 21, ecy + 16, 16, 164, 6.8, (35, 34, 32, 255)))
            # Half-lid cel: opaque skin cover over top ~62% of pupil + smooth upper lid crease!
            d_half.pieslice([ecx - rad, ecy - rad, ecx + rad, ecy + rad], start=180, end=360, fill=(*face_rgb, 255))
            d_half.rectangle([ecx - rad, ecy - 2, ecx + rad, ecy + 7], fill=(*face_rgb, 255))
            half_arcs.append((ecx - 22, ecy - 4, ecx + 22, ecy + 14, 14, 166, 6.4, (35, 34, 32, 255)))
            print(f"sp10B eye cel sprites at ({ecx:.1f}, {ecy:.1f}), rad={rad}, face_rgb={face_rgb}")

    # Fill uniform face_rgb across ALL RGB pixels before blurring alpha -> ZERO dark halo outline!
    def feather_skin_and_compose(skin_im: Image.Image, arcs: list, out_fn: str):
        sa = np.array(skin_im)
        sa[:, :, 0] = face_rgb[0]
        sa[:, :, 1] = face_rgb[1]
        sa[:, :, 2] = face_rgb[2]
        al = Image.fromarray(sa[:, :, 3], "L").filter(ImageFilter.GaussianBlur(radius=1.2))
        sa[:, :, 3] = np.array(al)
        base = Image.fromarray(sa, "RGBA")
        lid_im = _draw_supersampled_arc(1920, 1080, arcs, ss=4)
        comp = Image.alpha_composite(base, lid_im)
        comp.save(os.path.join(OUT, out_fn))

    feather_skin_and_compose(skin_full, closed_arcs, "sp10b_blink.png")
    feather_skin_and_compose(skin_half, half_arcs, "sp10b_blink_half.png")

    # 5. sp14 Kit knowing blink cel sprites (x>=962 covers 100% of left eye outline, bilinear face-shaded patch, 4x AA!)
    sp14 = Image.open(os.path.join(ILLUS, "sp14_chilly_breeze.jpg")).convert("RGB")
    arr14 = np.array(sp14)
    h14, w14, _ = arr14.shape
    kface_ref = np.median(arr14[422:442, 1005:1055].reshape(-1, 3), axis=0).astype(np.float32)

    patch_full14 = np.zeros((h14, w14, 4), dtype=np.uint8)
    patch_half14 = np.zeros((h14, w14, 4), dtype=np.uint8)
    arcs_full14 = []
    arcs_half14 = []
    # Left eye scan [962..1009], Right eye scan [1030..1082] (safely right of head ink x=959!)
    for (xlo, xhi) in [(962, 1009), (1030, 1082)]:
        patch = arr14[450:479, xlo:xhi]
        diff_f = np.sqrt(np.sum((patch.astype(np.float32) - kface_ref) ** 2, axis=2))
        ys, xs = np.where(diff_f > 22)
        if len(xs) > 20:
            ex0 = max(962, xlo + int(xs.min()) - 2)
            ex1 = xlo + int(xs.max()) + 2
            ey0 = 450 + int(ys.min()) - 2
            ey1 = 450 + int(ys.max()) + 2
            # Bilinear vertical skin gradient sampled cleanly right above & below THIS eye!
            top_rgb = np.median(arr14[max(0, ey0 - 8):max(1, ey0 - 2), ex0 + 4:ex1 - 4].reshape(-1, 3), axis=0).astype(np.float32)
            bot_rgb = np.median(arr14[min(h14 - 1, ey1 + 3):min(h14, ey1 + 9), ex0 + 4:ex1 - 4].reshape(-1, 3), axis=0).astype(np.float32)
            ecx = 0.5 * (ex0 + ex1)
            ecy = 0.5 * (ey0 + ey1)
            erx = 0.5 * (ex1 - ex0) + 1.5
            ery = 0.5 * (ey1 - ey0) + 1.5
            for y in range(max(0, ey0 - 2), min(h14, ey1 + 3)):
                ty = np.clip((y - ey0) / float(max(1, ey1 - ey0)), 0.0, 1.0)
                rgb = np.clip(top_rgb * (1.0 - ty) + bot_rgb * ty, 0, 255).astype(np.uint8)
                for x in range(max(962, ex0 - 2), min(w14, ex1 + 3)):
                    d_ell = math.sqrt(((x - ecx) / erx) ** 2 + ((y - ecy) / ery) ** 2)
                    if d_ell <= 1.0:
                        # Soft outer alpha feather on final 0.16 of ellipse radius
                        a_val = int(round(np.clip((1.0 - d_ell) / 0.16, 0.0, 1.0) * 255.0))
                        if a_val > patch_full14[y, x, 3]:
                            patch_full14[y, x, :3] = rgb
                            patch_full14[y, x, 3] = a_val
                        # Half-lid covers top 58% of eye cleanly
                        if y <= int(ecy + 1):
                            if a_val > patch_half14[y, x, 3]:
                                patch_half14[y, x, :3] = rgb
                                patch_half14[y, x, 3] = a_val
            arcs_full14.append((ex0 + 3, 454, ex1 - 3, 471, 12, 168, 3.2, (30, 30, 32, 255)))
            arcs_half14.append((ex0 + 3, 453, ex1 - 3, 466, 10, 170, 3.0, (30, 30, 32, 255)))
            print(f"sp14 Kit eye cel: x=[{ex0}..{ex1}], y=[{ey0}..{ey1}], top={top_rgb.astype(int).tolist()}, bot={bot_rgb.astype(int).tolist()}")

    comp14_full = Image.alpha_composite(
        Image.fromarray(patch_full14, "RGBA"),
        _draw_supersampled_arc(w14, h14, arcs_full14, ss=4),
    )
    comp14_half = Image.alpha_composite(
        Image.fromarray(patch_half14, "RGBA"),
        _draw_supersampled_arc(w14, h14, arcs_half14, ss=4),
    )
    comp14_full.save(os.path.join(OUT, "sp14_kit_blink.png"))
    comp14_half.save(os.path.join(OUT, "sp14_kit_blink_half.png"))

    # 6. sp14 Pip shiver cutout: ONLY Pip + close shiver arcs!
    # Keep horizon line (y=554..564 outside Pip coat), ground grass tufts, & right breeze curl (x>=435) 100% STATIC!
    arr14f = arr14.astype(np.float32)
    bx0, by0, bx1, by1 = 218, 350, 440, 706
    x_l, x_r = 212, 444
    bg14 = arr14f.copy()
    for y in range(345, 712):
        col_l = np.median(arr14f[y, 180:206, :], axis=0)
        if 490 <= y <= 566:
            col_r = col_l
        else:
            col_r = np.median(arr14f[y, 448:468, :], axis=0)
        for x in range(x_l, x_r + 1):
            t = (x - x_l) / float(x_r - x_l)
            bg14[y, x] = col_l * (1 - t) + col_r * t

    diff14 = np.sqrt(np.sum((arr14f[by0:by1, bx0:bx1] - bg14[by0:by1, bx0:bx1]) ** 2, axis=2))
    is_bg14 = diff14 < 22.0
    ch14, cw14 = is_bg14.shape
    out14 = np.zeros((ch14, cw14), dtype=bool)
    q = deque()
    for x in range(cw14):
        for y in (0, ch14 - 1):
            if is_bg14[y, x] and not out14[y, x]:
                out14[y, x] = True
                q.append((y, x))
    for y in range(ch14):
        for x in (0, cw14 - 1):
            if is_bg14[y, x] and not out14[y, x]:
                out14[y, x] = True
                q.append((y, x))
    while q:
        cy, cx = q.popleft()
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            ny, nx = cy + dy, cx + dx
            if 0 <= ny < ch14 and 0 <= nx < cw14 and not out14[ny, nx] and is_bg14[ny, nx]:
                out14[ny, nx] = True
                q.append((ny, nx))
    fg14 = ~out14

    # Surgical exclusions (in global plate coords -> local coords):
    ly, lx = np.indices((ch14, cw14))
    gx, gy = lx + bx0, ly + by0
    # (a) Exclude horizon line stubs outside Pip's coat outline (x < 288 or x > 407) in y=[552..565]
    hor_stub = (gy >= 552) & (gy <= 565) & ((gx < 288) | (gx > 407))
    # (b) Exclude ground grass tufts left & right of Pip's shoes (y >= 670 and (x < 308 or x > 382))
    grass_tufts = (gy >= 670) & ((gx < 308) | (gx > 382))
    # (c) Exclude any leading tip of the long pale right breeze curl (y in [521..538] and x >= 416)
    breeze_tip = (gy >= 521) & (gy <= 538) & (gx >= 416)
    fg14 = fg14 & (~hor_stub) & (~grass_tufts) & (~breeze_tip)

    fg14_f = ndimage.gaussian_filter(fg14.astype(np.float32), sigma=0.6)
    alpha14 = np.where(fg14, 255.0, np.clip(fg14_f * 255.0, 0, 255))
    pip14 = np.zeros((h14, w14, 4), dtype=np.uint8)
    pip14[by0:by1, bx0:bx1, :3] = arr14[by0:by1, bx0:bx1]
    pip14[by0:by1, bx0:bx1, 3] = alpha14.astype(np.uint8)

    sp14_bg = arr14f.copy()
    fg14_dil = ndimage.binary_dilation(fg14, iterations=2)
    # Never overwrite the untouched horizon line outside Pip's coat or grass tufts!
    fg14_dil = fg14_dil & (~hor_stub) & (~grass_tufts) & (~breeze_tip)
    sp14_bg[by0:by1, bx0:bx1][fg14_dil] = bg14[by0:by1, bx0:bx1][fg14_dil]
    save_rgba(pip14, "sp14_pip_shiver.png")
    save_rgb(Image.fromarray(np.clip(sp14_bg, 0, 255).astype(np.uint8), "RGB"), "sp14_bg_no_pip.jpg")
    print("Prepared forensic-clean Tier-1 character & cel-blink layers!")


def main():
    prep_icon_ball()
    prep_icon_house()
    prep_icon_sunset()
    prep_icon_flashlight()

    # Non-mirrored organic grass extensions (sampled strictly at blade-free columns!)
    extend_square_horizontal(
        "cover_front.jpg",
        "cover_front_16x9.jpg",
        mode="organic_grass",
        grass_spec={
            "gy": 830,
            "sky_feath_y": 872,
            # Left wing (420px): exact hill-matched non-mirrored meadow sections (961->961, 956->956, 963->963!)
            "left_patches": [(873, 1053, 0), (38, 229, 6), (918, 1053, 2)],
            # Right wing (420px): exact hill-matched non-mirrored meadow sections (962->962, 952->952, 961->961!)
            "right_patches": [(69, 244, 2), (873, 1053, 0), (10, 134, 4)],
        },
    )
    extend_square_horizontal(
        "p01_half_title_ball.jpg",
        "p01_half_title_16x9.jpg",
        mode="flat",
        flat_rgb=np.array([247, 243, 231], dtype=np.float32),
    )
    sp10_fixed = fix_sp10_three_arms(Image.open(os.path.join(ILLUS, "sp10_left_scoop.jpg")))
    extend_square_horizontal(
        "sp10_left_scoop.jpg",
        "sp10_left_16x9.jpg",
        mode="organic_grass",
        grass_spec={
            "gy": 835,
            "sky_feath_y": 890,
            # Clean non-Pip meadow spans on sp10_left_scoop: left [34..205], right [541..1059] (518px!)
            "left_patches": [(580, 820, 0), (835, 1045, 0)],
            "right_patches": [(620, 880, 0), (34, 205, 0)],
        },
        src_image=sp10_fixed,
    )
    extend_square_horizontal("sp10_right_closeup.jpg", "sp10_right_16x9.jpg", mode="gradient")
    prep_sp11_clean_sky()
    prep_tier1_character_layers()


if __name__ == "__main__":
    main()
