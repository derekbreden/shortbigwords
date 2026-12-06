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
    Image.fromarray(arr.astype(np.uint8), "RGBA").save(p)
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
    All saved in the full 390x324 coordinate frame so CSS stacking is pixel-exact!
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

    # Largest component = ball
    comps.sort(key=lambda c: -c["area"])
    ball_c = comps[0]
    rest = comps[1:]
    # Moon is top-right (cy < 90, cx > 240) and noticeably larger than a dash
    moon_candidates = [c for c in rest if c["cy"] < 95 and c["cx"] > 230]
    moon_c = max(moon_candidates, key=lambda c: c["area"])
    dashes = [c for c in rest if c["cid"] != moon_c["cid"]]
    # Order dashes left-to-right (follows bounce arc naturally from ball apex down to bounce point and up right!)
    dashes.sort(key=lambda c: c["cx"])

    def mask_layer(cid_list):
        m = np.isin(labeled, cid_list)
        # Include 1px anti-aliased fringe around mask
        m_dil = ndimage.binary_dilation(m, iterations=1)
        out = np.zeros_like(arr)
        out[m_dil] = arr[m_dil]
        # Zero out pixels belonging to OTHER labeled components
        other = (labeled > 0) & (~m)
        out[other] = 0
        return out

    save_rgba(mask_layer([ball_c["cid"]]), "icon_ball_only.png")
    save_rgba(mask_layer([moon_c["cid"]]), "icon_ball_moon.png")
    # Save combined dashes layer AND individual dashes ordered along bounce arc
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
      - icon_house_smoke.png  (detached curly chimney smoke wisp)
      - icon_house_glow.png   (warm golden glow mask over yellow door & 4-pane window)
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
    save_rgba(smoke, "icon_house_smoke.png")

    # Warm golden door & window glow mask (pixels where R>215, G>165, B<140 inside cottage)
    r, g, b, a = arr[:, :, 0].astype(int), arr[:, :, 1].astype(int), arr[:, :, 2].astype(int), arr[:, :, 3]
    warm = (a > 128) & (r > 210) & (g > 155) & (b < 140) & ((r - b) > 75)
    glow = np.zeros_like(arr)
    glow[warm] = [255, 224, 130, 255]
    glow_im = Image.fromarray(glow, "RGBA").filter(ImageFilter.GaussianBlur(radius=6))
    glow_im.save(os.path.join(OUT, "icon_house_glow.png"))
    print(f"icon_house: body={areas[0][1]}px, smoke_parts={len(smoke_ids)}, glow_px={int(warm.sum())}")


def prep_icon_sunset():
    """
    Split icon_sunset_cut.png (625x260 RGBA) into:
      - icon_sunset_sky.png     (blue sky dome with sun cleanly backfilled in #6D87A0)
      - icon_sunset_sun.png     (amber sun + black arch outline, cleanly clipped above horizon)
      - icon_sunset_horizon.png (horizontal ink horizon bar)
    """
    im = Image.open(os.path.join(ILLUS, "icon_sunset_cut.png")).convert("RGBA")
    arr = np.array(im)
    h, w, _ = arr.shape
    r, g, b, a = arr[:, :, 0].astype(int), arr[:, :, 1].astype(int), arr[:, :, 2].astype(int), arr[:, :, 3]

    # Sample sky dome median RGB
    sky_mask = (a > 200) & (b > r + 15) & (r > 80) & (r < 145)
    sky_rgb = np.median(arr[sky_mask, :3], axis=0).astype(np.uint8)

    # Horizon line sits near y=91..95% (around y=236..248)
    dark = (a > 128) & (r < 65) & (g < 65) & (b < 65)
    row_dark = dark.sum(axis=1)
    horiz_y = int(np.argmax(row_dark[int(h * 0.80):]) + int(h * 0.80))

    # Sun amber fill: R > 190, G > 140, B < 145 above horizon
    sun_fill = (a > 128) & (r > 180) & (g > 135) & (b < 145) & ((r - b) > 55)
    sun_fill[horiz_y - 2:, :] = False
    # Include the charcoal semicircular ink arch tightly bordering the sun (dilate 12px and intersect dark above horizon)
    near_sun = ndimage.binary_dilation(sun_fill, iterations=12)
    sun_arch = near_sun & dark
    sun_arch[horiz_y - 2:, :] = False
    sun_full = ndimage.binary_closing(sun_fill | sun_arch, iterations=2)
    sun_full[horiz_y - 2:, :] = False

    # Sky layer: replace dilated sun_full region with sampled sky_rgb so zero dark halo fringe remains!
    sky_out = arr.copy()
    sun_erase = ndimage.binary_dilation(sun_full, iterations=4)
    sun_erase[horiz_y - 1:, :] = False
    sky_out[sun_erase, 0] = sky_rgb[0]
    sky_out[sun_erase, 1] = sky_rgb[1]
    sky_out[sun_erase, 2] = sky_rgb[2]
    # Remove horizon bar from sky layer (horizon goes on top so sinking sun slips behind it cleanly!)
    sky_out[horiz_y - 1:, :, 3] = 0
    save_rgba(sky_out, "icon_sunset_sky.png")

    # Sun layer (clean above horizon, with slight AA edge)
    sun_out = np.zeros_like(arr)
    sun_keep = ndimage.binary_dilation(sun_full, iterations=1)
    sun_keep[horiz_y:, :] = False
    sun_out[sun_keep] = arr[sun_keep]
    # Soften pixels that were pure sky_rgb right outside arch
    is_sky_fringe = sun_keep & (~sun_full) & (b > r + 10)
    sun_out[is_sky_fringe, 3] = 0
    save_rgba(sun_out, "icon_sunset_sun.png")

    # Horizon layer
    hor_out = np.zeros_like(arr)
    hor_out[horiz_y - 3:, :] = arr[horiz_y - 3:, :]
    # Mask out any stray sun/sky above the dark bar
    hor_bar = np.zeros((h, w), dtype=bool)
    hor_bar[horiz_y - 3:, :] = (a[horiz_y - 3:, :] > 20) & (r[horiz_y - 3:, :] < 110)
    hor_out[~hor_bar] = 0
    save_rgba(hor_out, "icon_sunset_horizon.png")
    print(f"icon_sunset: sky_rgb={sky_rgb.tolist()}, horiz_y={horiz_y}, sun_px={int(sun_full.sum())}")


def prep_icon_flashlight():
    """
    Split icon_flashlight_cut.png (571x404 RGBA) into:
      - icon_flashlight_body.png (terracotta torch body + ink lens rim)
      - icon_flashlight_beam.png (warm yellow cone + spotlight grass oval)
    """
    im = Image.open(os.path.join(ILLUS, "icon_flashlight_cut.png")).convert("RGBA")
    arr = np.array(im)
    r, g, b, a = arr[:, :, 0].astype(int), arr[:, :, 1].astype(int), arr[:, :, 2].astype(int), arr[:, :, 3]
    # Yellow beam cone: R>215, G>180, B<160 and (G - B) > 55 (terracotta body has R~180, G~105, B~70)
    yellow = (a > 20) & (r > 210) & (g > 175) & ((g - b) > 45)
    # Also capture tiny dark ink grass blades completely surrounded by yellow spotlight oval (x > 250, y > 260)
    ys, xs = np.indices((arr.shape[0], arr.shape[1]))
    grass_zone = (xs > 260) & (ys > 260) & (a > 20)
    beam_mask = ndimage.binary_closing(yellow | grass_zone, iterations=3)
    # Remove any pixels inside the dark lens rim / torch body (upper-left region where x + y < 380 and not yellow)
    body_seed = (a > 20) & (~yellow) & (xs < 275) & (ys < 250)
    body_mask = ndimage.binary_dilation(body_seed, iterations=1)
    beam_mask = beam_mask & (~body_mask)

    body_out = np.zeros_like(arr)
    body_out[body_mask] = arr[body_mask]
    beam_out = np.zeros_like(arr)
    beam_out[beam_mask] = arr[beam_mask]

    save_rgba(body_out, "icon_flashlight_body.png")
    save_rgba(beam_out, "icon_flashlight_beam.png")
    print(f"icon_flashlight: body_px={int(body_mask.sum())}, beam_px={int(beam_mask.sum())}")


def extend_square_horizontal(src_name: str, out_name: str, target_w: int = 1920, target_h: int = 1080, mode: str = "gradient", flat_rgb=None, feather: int = 56):
    """
    Seamlessly extend a 1024x1024 square plate into 1920x1080:
      - mode="flat": fill wings with flat_rgb and cosine-feather edge strips.
      - mode="gradient": replicate left/right edge column profiles (median of 12px outer strip per row)
        with smooth cosine feathering (invisible on smooth vertical gradients like cover_front & sp10!).
      - mode="mirror_grad": mirror outer strip for textured ground/grass while smoothly blending sky.
    """
    im = Image.open(os.path.join(ILLUS, src_name)).convert("RGB")
    sq = im.resize((target_h, target_h), Image.Resampling.LANCZOS)
    sq_arr = np.array(sq, dtype=np.float32)

    canvas = np.zeros((target_h, target_w, 3), dtype=np.float32)
    x0 = (target_w - target_h) // 2  # 420
    x1 = x0 + target_h               # 1500

    if mode == "flat":
        if flat_rgb is None:
            border = np.concatenate([sq_arr[:, :8, :].reshape(-1, 3), sq_arr[:, -8:, :].reshape(-1, 3)], axis=0)
            flat_rgb = np.median(border, axis=0)
        canvas[:, :, :] = flat_rgb
        canvas[:, x0:x1, :] = sq_arr
        for dx in range(feather):
            t = 0.5 - 0.5 * math.cos(math.pi * dx / float(feather - 1))
            canvas[:, x0 + dx, :] = flat_rgb * (1 - t) + sq_arr[:, dx, :] * t
            canvas[:, x1 - 1 - dx, :] = flat_rgb * (1 - t) + sq_arr[:, target_h - 1 - dx, :] * t
    elif mode == "gradient":
        left_prof = np.median(sq_arr[:, 4:18, :], axis=1)   # (H, 3)
        right_prof = np.median(sq_arr[:, -18:-4, :], axis=1)
        canvas[:, :x0, :] = left_prof[:, None, :]
        canvas[:, x1:, :] = right_prof[:, None, :]
        canvas[:, x0:x1, :] = sq_arr
        for dx in range(feather):
            t = 0.5 - 0.5 * math.cos(math.pi * dx / float(feather - 1))
            canvas[:, x0 + dx, :] = left_prof * (1 - t) + sq_arr[:, dx, :] * t
            canvas[:, x1 - 1 - dx, :] = right_prof * (1 - t) + sq_arr[:, target_h - 1 - dx, :] * t
    elif mode == "mirror_grass":
        # Mirror outer 260px strips smoothly to extend grass/meadow texture + sky seamlessly!
        left_strip = sq_arr[:, :x0, :][:, ::-1, :]
        right_strip = sq_arr[:, -x0:, :][:, ::-1, :]
        # For mirror_grass on cover_front / sp10_left, avoid mirroring characters near edges by using outer 180px tiled/mirrored
        band = 180
        l_mir = sq_arr[:, :band, :][:, ::-1, :]
        r_mir = sq_arr[:, -band:, :][:, ::-1, :]
        # Build 420px wing by repeating mirrored/normal 180px seamless waves
        l_wing = np.concatenate([sq_arr[:, :60, :], l_mir, sq_arr[:, :band, :]], axis=1)
        # Better: pure smooth gradient for sky + gentle mirrored outer 140px strip for grass!
        left_prof = np.median(sq_arr[:, 6:20, :], axis=1)
        right_prof = np.median(sq_arr[:, -20:-6, :], axis=1)
        canvas[:, :x0, :] = left_prof[:, None, :]
        canvas[:, x1:, :] = right_prof[:, None, :]
        # In the bottom 22% (grass/meadow band), mirror outer 140px segments seamlessly
        gy = int(target_h * 0.78)
        def tile_mirror(strip_140, width):
            # strip_140 goes from edge inward; build [edge..inward] mirrored outwards cleanly
            rev = strip_140[:, ::-1, :]
            fwd = strip_140
            chunks = []
            flip = True
            total = 0
            while total < width:
                chunks.append(rev if flip else fwd)
                total += strip_140.shape[1]
                flip = not flip
            cat = np.concatenate(chunks, axis=1)
            return cat[:, -width:, :]
        # Left wing: rightmost col of wing touches sq_arr[:, 0]
        l_patch = sq_arr[gy:, :140, :]
        l_chunks = [l_patch[:, ::-1, :], l_patch, l_patch[:, ::-1, :]]
        l_grass = np.concatenate(l_chunks, axis=1)[:, -x0:, :]
        # Right wing: leftmost col of wing touches sq_arr[:, -1]
        r_patch = sq_arr[gy:, -140:, :]
        r_chunks = [r_patch[:, ::-1, :], r_patch, r_patch[:, ::-1, :]]
        r_grass = np.concatenate(r_chunks, axis=1)[:, :x0, :]
        # Soft vertical blend at gy over 36px
        canvas[gy:, :x0, :] = l_grass
        canvas[gy:, x1:, :] = r_grass
        for dy in range(36):
            t = 0.5 - 0.5 * math.cos(math.pi * dy / 35.0)
            canvas[gy + dy, :x0, :] = left_prof[gy + dy] * (1 - t) + l_grass[dy] * t
            canvas[gy + dy, x1:, :] = right_prof[gy + dy] * (1 - t) + r_grass[dy] * t
        canvas[:, x0:x1, :] = sq_arr
        for dx in range(24):
            t = 0.5 - 0.5 * math.cos(math.pi * dx / 23.0)
            canvas[:, x0 + dx, :] = canvas[:, x0 - 1, :] * (1 - t) + sq_arr[:, dx, :] * t
            canvas[:, x1 - 1 - dx, :] = canvas[:, x1, :] * (1 - t) + sq_arr[:, target_h - 1 - dx, :] * t

    out_im = Image.fromarray(np.clip(canvas, 0, 255).astype(np.uint8), "RGB")
    save_rgb(out_im, out_name)
    print(f"Extended {src_name} -> {out_name} ({target_w}x{target_h}, mode={mode})")


def prep_sp11_clean_sky():
    """
    Create sp11_no_firefly.jpg: cleanly paints out the single glowing firefly at (85.37%, 85.44%)
    using smooth row-interpolated twilight sky so we can spark/bloom the first firefly live
    right on 'Oh—look!'
    """
    im = Image.open(os.path.join(ILLUS, "sp11_high_sky.jpg")).convert("RGB")
    arr = np.array(im, dtype=np.float32)
    h, w, _ = arr.shape
    cx, cy = int(w * 0.8537), int(h * 0.8544)
    rx, ry = 56, 48
    # Sample clean left & right vertical sky columns outside the halo
    x_l = max(0, cx - rx - 10)
    x_r = min(w - 1, cx + rx + 10)
    yy, xx = np.ogrid[:h, :w]
    dist = np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2)
    blend = np.clip((1.0 - dist) * 2.5, 0.0, 1.0)
    # Cosine smooth blend
    blend = 0.5 - 0.5 * np.cos(math.pi * blend)
    for y in range(max(0, cy - ry - 2), min(h, cy + ry + 3)):
        # Do not overwrite dark ink grass blades! Only paint warm sky/halo pixels above grass
        col_l = np.median(arr[y, max(0, x_l - 8):x_l + 1, :], axis=0)
        col_r = np.median(arr[y, x_r:min(w, x_r + 9), :], axis=0)
        for x in range(max(0, cx - rx), min(w, cx + rx + 1)):
            bval = blend[y, x]
            if bval <= 0:
                continue
            # Preserve dark grass blade strokes ONLY below grass horizon (y > 87.8%), NOT the firefly's own ink body at y~85.4%!
            px = arr[y, x]
            luma = 0.299 * px[0] + 0.587 * px[1] + 0.114 * px[2]
            if y > int(h * 0.878) and luma < 80:
                continue
            t = (x - (cx - rx)) / float(2 * rx)
            clean = col_l * (1 - t) + col_r * t
            arr[y, x] = px * (1 - bval) + clean * bval
    out_im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
    save_rgb(out_im, "sp11_no_firefly.jpg")
    print(f"Prepared sp11_no_firefly.jpg (firefly removed at {cx},{cy})")


def extract_on_flat_bg(src_name: str, bbox_pct: tuple, bg_rgb: tuple, tol: float = 24.0):
    """
    Flood-fill outside-in from the boundary of bbox_pct on a flat-cream plate to get
    a crisp RGBA cutout of the subject + a flat-backfilled clean background plate!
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

    # BFS from crop perimeter so cream interiors inside ink outlines stay 100% OPAQUE!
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
    # Soft 1px alpha feather on perimeter edge
    fg_f = ndimage.gaussian_filter(fg.astype(np.float32), sigma=0.6)
    alpha = np.where(fg, 255.0, np.clip(fg_f * 255.0, 0, 255))

    cut_full = np.zeros((h, w, 4), dtype=np.uint8)
    cut_full[y0:y1, x0:x1, :3] = np.clip(crop, 0, 255).astype(np.uint8)
    cut_full[y0:y1, x0:x1, 3] = alpha.astype(np.uint8)

    clean_bg = arr.copy()
    fg_dil = ndimage.binary_dilation(fg, iterations=2)
    clean_bg[y0:y1, x0:x1][fg_dil] = bg
    return cut_full, Image.fromarray(np.clip(clean_bg, 0, 255).astype(np.uint8), "RGB")


def prep_tier1_character_layers():
    """
    Surgical Tier-1 Gold character & prop layers verified artifact-free by Visual Auditor & Critic:
      1) sp02 airborne Kit hover (flat #F5F1E5, zero ground contact!)
      2) sp04_left Kit slumped walk & sp04_right Kit brake + dropped ball (flat #F7F3E7, zero horizon!)
      3) p03_title_play mid-air tossed ball (flat #F7F3E8)
      4) sp10_right_closeup Kit blink overlay (pure flat cream face!)
      5) sp14 Kit knowing blink overlay + Pip shiver cutout over clean horizontal dusk/slate backfill!
    """
    # 1. sp02 airborne Kit (crop cleanly above ground grass tuft!)
    kit_cut, sp02_bg = extract_on_flat_bg("sp02_catch.jpg", (0.635, 0.43, 0.855, 0.848), (245, 241, 229), tol=26.0)
    save_rgba(kit_cut, "sp02_kit_airborne.png")
    save_rgb(sp02_bg, "sp02_bg_no_kit.jpg")

    # 2. sp04_left Kit (keep only the main connected Kit component so ground tuft stays planted!)
    kit4l, sp04l_bg = extract_on_flat_bg("sp04_left_step.jpg", (0.35, 0.45, 0.625, 0.90), (247, 243, 231), tol=26.0)
    # Remove tiny detached grass tuft at bottom-left of bbox (x < 440, y > 840)
    orig4l = np.array(Image.open(os.path.join(ILLUS, "sp04_left_step.jpg")).convert("RGB"))
    bg4l_arr = np.array(sp04l_bg)
    tuft_zone = np.zeros(kit4l.shape[:2], dtype=bool)
    tuft_zone[840:920, 355:445] = True
    kit4l[tuft_zone] = 0
    bg4l_arr[tuft_zone] = orig4l[tuft_zone]
    save_rgba(kit4l, "sp04_left_kit.png")
    save_rgb(Image.fromarray(bg4l_arr, "RGB"), "sp04_left_bg.jpg")

    # On sp04_right, separate Kit cleanly above/right of detached ball (x=0.405..0.725) AND dropped ball
    kit4r, sp04r_mid = extract_on_flat_bg("sp04_right_wait.jpg", (0.406, 0.42, 0.725, 0.90), (246, 242, 230), tol=26.0)
    ball4r, _ = extract_on_flat_bg("sp04_right_wait.jpg", (0.315, 0.795, 0.402, 0.885), (246, 242, 230), tol=26.0)
    mid_arr = np.array(sp04r_mid, dtype=np.float32)
    bmask = ndimage.binary_dilation(ball4r[:, :, 3] > 20, iterations=2)
    mid_arr[bmask] = [246, 242, 230]
    save_rgba(kit4r, "sp04_right_kit.png")
    save_rgba(ball4r, "sp04_right_ball.png")
    save_rgb(Image.fromarray(mid_arr.astype(np.uint8), "RGB"), "sp04_right_bg.jpg")

    # 3. p03_title_play mid-air ball (45..55%, 62..73%)
    ball_p03, p03_bg = extract_on_flat_bg("p03_title_play.jpg", (0.45, 0.625, 0.55, 0.725), (247, 243, 232), tol=24.0)
    save_rgba(ball_p03, "p03_ball.png")
    save_rgb(p03_bg, "p03_bg_no_ball.jpg")

    # 4. sp10_right_closeup Kit blink overlay (in 1920x1080 extended coords!)
    # Inspect actual eye pixels in sp10_right_16x9.jpg to build an exact skin-matched blink overlay
    sp10r = Image.open(os.path.join(OUT, "sp10_right_16x9.jpg")).convert("RGB")
    r_arr = np.array(sp10r)
    # Square occupies x=[420..1500], y=[0..1080]. Eyes around sq x=38.5% -> 420+416=836, x=61.5% -> 420+664=1084, y=74.5% -> 805
    # Sample face skin color between eyes (x=940..980, y=760..800)
    face_rgb = tuple(int(v) for v in np.median(r_arr[760:800, 940:980].reshape(-1, 3), axis=0))
    blink10 = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    draw10 = ImageDraw.Draw(blink10)
    # Find exact dark eye dot centroids in [790..880, 760..850] and [1040..1130, 760..850]
    for (xlo, xhi) in [(790, 880), (1040, 1130)]:
        patch = r_arr[760:850, xlo:xhi]
        luma = 0.299 * patch[:, :, 0] + 0.587 * patch[:, :, 1] + 0.114 * patch[:, :, 2]
        ys, xs = np.where(luma < 70)
        if len(xs) > 10:
            ecx = xlo + float(xs.mean())
            ecy = 760 + float(ys.mean())
            rad = max(14, int((xs.max() - xs.min()) * 0.72) + 5)
            draw10.ellipse([ecx - rad, ecy - rad, ecx + rad, ecy + rad], fill=(*face_rgb, 255))
            # Gentle curved closed-eye line matching hand-ink stroke (#232220)
            draw10.arc([ecx - 19, ecy - 10, ecx + 19, ecy + 14], start=15, end=165, fill=(35, 34, 32, 255), width=5)
            print(f"sp10B eye detected at ({ecx:.1f}, {ecy:.1f}), face_rgb={face_rgb}")
    blink10.save(os.path.join(OUT, "sp10b_blink.png"))

    # 5. sp14 Kit knowing blink overlay (in native 1376x768 plate coords!)
    # Kit has iconic Jon Klassen wide oval side-eyes on cool twilight blue-cream face!
    sp14 = Image.open(os.path.join(ILLUS, "sp14_chilly_breeze.jpg")).convert("RGB")
    arr14 = np.array(sp14)
    h14, w14, _ = arr14.shape
    # Sample Kit's forehead cool blue-cream color cleanly (above eyes: x=[1005..1055], y=[420..442])
    kface_rgb = tuple(int(v) for v in np.median(arr14[422:442, 1005:1055].reshape(-1, 3), axis=0))
    # Find BOTH white/outlined oval eyes inside x=[978..1068], y=[446..478]
    # Left oval eye spans ~x=985..1016, Right oval eye spans ~x=1030..1064, centered vertically around y=461
    # Detect exact bounding boxes of the two eyes by bright-white sclera OR dark outline inside face
    blink14 = Image.new("RGBA", (w14, h14), (0, 0, 0, 0))
    draw14 = ImageDraw.Draw(blink14)
    # Keep strictly inside Kit's left cheek ink boundary (x >= 967) and match symmetric eyelid arc heights!
    for (xlo, xhi) in [(967, 1007), (1032, 1079)]:
        patch = arr14[452:477, xlo:xhi]
        diff_f = np.sqrt(np.sum((patch.astype(np.float32) - np.array(kface_rgb, dtype=np.float32)) ** 2, axis=2))
        ys, xs = np.where(diff_f > 24)
        if len(xs) > 20:
            ex0, ex1 = max(967, xlo + int(xs.min()) - 2), xlo + int(xs.max()) + 2
            ey0, ey1 = 452 + int(ys.min()) - 1, 452 + int(ys.max()) + 1
            draw14.ellipse([ex0, ey0, ex1, ey1], fill=(*kface_rgb, 255))
            draw14.arc([ex0 + 4, 455, ex1 - 4, 471], start=12, end=168, fill=(32, 32, 34, 255), width=3)
            print(f"sp14 Kit oval eye patched: x=[{ex0}..{ex1}], y=[{ey0}..{ey1}], kface_rgb={kface_rgb}")
    blink14.save(os.path.join(OUT, "sp14_kit_blink.png"))

    # 6. sp14 Pip shiver cutout over clean horizontal-gradient sky + horizon + ground backfill
    arr14f = arr14.astype(np.float32)
    # Build clean horizontal row-interpolated background across Pip's bbox x=[218..438], y=[350..712]
    # Sample x_l on clean left sky (170..205) and use vertical median on x_r (455..485) avoiding the thin pale breeze curl!
    x_l, x_r = 212, 444
    bg14 = arr14f.copy()
    for y in range(345, 718):
        col_l = np.median(arr14f[y, 180:206, :], axis=0)
        # On right side, avoid the pale breeze line around y=505..545 by using left-side clean sky/horizon profile when y in [495..555]
        if 495 <= y <= 555:
            col_r = col_l
        else:
            col_r = np.median(arr14f[y, 448:468, :], axis=0)
        for x in range(x_l, x_r + 1):
            t = (x - x_l) / float(x_r - x_l)
            bg14[y, x] = col_l * (1 - t) + col_r * t
    # Segment Pip by diff against clean row-interpolated bg14 inside Pip's bbox
    diff14 = np.sqrt(np.sum((arr14f[350:712, 218:438] - bg14[350:712, 218:438]) ** 2, axis=2))
    is_bg14 = diff14 < 22.0
    ch14, cw14 = is_bg14.shape
    out14 = np.zeros((ch14, cw14), dtype=bool)
    q = deque()
    for x in range(cw14):
        for y in (0, ch14 - 1):
            if is_bg14[y, x] and not out14[y, x]:
                out14[y, x] = True; q.append((y, x))
    for y in range(ch14):
        for x in (0, cw14 - 1):
            if is_bg14[y, x] and not out14[y, x]:
                out14[y, x] = True; q.append((y, x))
    while q:
        cy, cx = q.popleft()
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            ny, nx = cy + dy, cx + dx
            if 0 <= ny < ch14 and 0 <= nx < cw14 and not out14[ny, nx] and is_bg14[ny, nx]:
                out14[ny, nx] = True; q.append((ny, nx))
    fg14 = ~out14
    # Keep shiver lines & Pip; fade alpha cleanly
    fg14_f = ndimage.gaussian_filter(fg14.astype(np.float32), sigma=0.6)
    alpha14 = np.where(fg14, 255.0, np.clip(fg14_f * 255.0, 0, 255))
    pip14 = np.zeros((h14, w14, 4), dtype=np.uint8)
    pip14[350:712, 218:438, :3] = arr14[350:712, 218:438]
    pip14[350:712, 218:438, 3] = alpha14.astype(np.uint8)
    # Build clean bg plate where ONLY Pip's dilated mask is replaced by bg14
    sp14_bg = arr14f.copy()
    fg14_dil = ndimage.binary_dilation(fg14, iterations=2)
    sp14_bg[350:712, 218:438][fg14_dil] = bg14[350:712, 218:438][fg14_dil]
    save_rgba(pip14, "sp14_pip_shiver.png")
    save_rgb(Image.fromarray(np.clip(sp14_bg, 0, 255).astype(np.uint8), "RGB"), "sp14_bg_no_pip.jpg")
    print("Prepared Tier-1 character & blink layers!")


def main():
    prep_icon_ball()
    prep_icon_house()
    prep_icon_sunset()
    prep_icon_flashlight()
    extend_square_horizontal("cover_front.jpg", "cover_front_16x9.jpg", mode="mirror_grass")
    extend_square_horizontal("p01_half_title_ball.jpg", "p01_half_title_16x9.jpg", mode="flat", flat_rgb=np.array([247, 243, 231], dtype=np.float32))
    extend_square_horizontal("sp10_left_scoop.jpg", "sp10_left_16x9.jpg", mode="mirror_grass")
    extend_square_horizontal("sp10_right_closeup.jpg", "sp10_right_16x9.jpg", mode="gradient")
    prep_sp11_clean_sky()
    prep_tier1_character_layers()


if __name__ == "__main__":
    main()
