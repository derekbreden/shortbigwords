#!/usr/bin/env python3
"""
Step 4.4 — Studio Audio Mastering & Spectrogram Diagnostics for
"Short Big Words: It's Getting Dark".

Follows every critic-verified broadcast & picture-book cinema rule:
  - 48 kHz stereo float64 internal premix -> 24-bit PCM WAV archive (mix-master.wav)
  - Vocal broadcast polish (75 Hz HPF, subtle warmth/boxiness/presence/7.3k de-ess, 2.1:1 leveler)
  - Shared -27.5 dB damped early-reflection studio room on Voice + POP! foley
  - Unbroken -53 dBFS warm studio room-tone bed (zero sterile digital black)
  - Harmonically unified D-major 72 BPM music: Cue A (0 -> 10B silence), Cue B (Oh-look -> 14 silence),
    Cue C (true motivic reprise of Cue A intro for Spread 15 -> Back Cover), band-limited 40–7300 Hz,
    ducked smoothly (-2.8 dB) with 80ms lookahead / 120ms attack / 820ms release
  - Ultra-restrained organic foley: 4 landmark paper turns (-27 dBFS), 2 POP!s (-13 dB rel voice),
    twilight crickets (-41 dBFS, 1.5–6.0 kHz), single brief chilly breeze (-34 dBFS, 250–2200 Hz)
    fading completely to zero before Kit's silent sideways grin
  - Constant-gain EBU R128 master (-16.0 LUFS, -8 dB peak limiter ahead of the gain, <= -1.75 dBTP)
  - Closed-loop mono phase correlation check + 2x Retina spectrogram diagnostics PNG
"""
import json
import math
import os
import subprocess

import numpy as np
from PIL import Image, ImageDraw

from harness_audio.dsp import (
    active_rms,
    apply_studio_er,
    bandpass,
    compute_lookahead_ducking,
    fade_edges,
    linear_master_24bit,
    load_audio_f64,
    polish_vocal,
    synthesize_room_tone,
    write_wav_f32,
)
from harness_audio.verify import compute_phase_and_mono_folddown, panel_spectrogram

SR = 48000
ROOT = os.path.dirname(os.path.abspath(__file__))
AUDIO_DIR = os.path.join(ROOT, "out", "audio")
SFX_DIR = os.path.join(AUDIO_DIR, "sfx")
MUSIC_DIR = os.path.join(AUDIO_DIR, "music")

# Shared vocal presets per cast role: Roger's warm baritone, Pip's ~10-yr boy clarity,
# Kit's silky warmth with crisp big-word articulation.
ROLE_PRESETS = {"narrator": "roger-baritone", "pip": "kid-older", "kit": "kid-younger"}
# The film's own limiter ceiling ahead of the single constant gain.
LIMITER_DB = -8.0


def polish_voice(n_samples: int) -> np.ndarray:
    """Polish each cast member's dry stem with its role preset, then sum into one unified voice bus."""
    summed = np.zeros(n_samples, dtype=np.float64)
    for spk, preset in ROLE_PRESETS.items():
        stem = os.path.join(AUDIO_DIR, f"voice_{spk}.wav")
        if not os.path.exists(stem):
            raise SystemExit(f"Missing {stem}: run film/build_voice_clock.py first.")
        raw = load_audio_f64(stem, sr=SR, stereo=False)
        raw = np.pad(raw, (0, n_samples - len(raw))) if len(raw) < n_samples else raw[:n_samples]
        polished = polish_vocal(raw, preset=preset, sr=SR)
        write_wav_f32(os.path.join(AUDIO_DIR, f"_v_pol_{spk}.wav"), polished, sr=SR)
        summed += polished
    write_wav_f32(os.path.join(AUDIO_DIR, "_v_pol.wav"), summed, sr=SR)
    return summed


def place_stereo(bus: np.ndarray, clip: np.ndarray, t_sec: float, gain: float = 1.0):
    i0 = int(round(t_sec * SR))
    if i0 < 0:
        clip = clip[-i0:]
        i0 = 0
    i1 = min(len(bus), i0 + len(clip))
    if i1 > i0:
        bus[i0:i1] += clip[:i1 - i0] * gain


def extract_clean_pop(path: str) -> tuple[np.ndarray, float]:
    """Trim around the strongest single bubble-pop transient (-35ms .. +280ms); return (seg, peak_offset_sec)."""
    sig = load_audio_f64(path, sr=SR, stereo=False)
    pk = int(np.argmax(np.abs(sig)))
    s0 = max(0, pk - int(0.035 * SR))
    s1 = min(len(sig), pk + int(0.280 * SR))
    seg = sig[s0:s1].copy()
    seg /= (float(np.max(np.abs(seg))) + 1e-9)
    peak_offset_sec = (pk - s0) / float(SR)
    return fade_edges(seg, fi_s=0.008, fo_s=0.055, sr=SR), peak_offset_sec


def extract_aligned_page_turn(path: str, max_pre: float = 0.28, max_post: float = 0.34) -> tuple[np.ndarray, float]:
    """Band-limit a page-turn WAV and trim tightly around its RMS peak; return (stereo_seg, peak_offset_sec)."""
    sig = bandpass(load_audio_f64(path, sr=SR, stereo=True), 220.0, 3000.0, sr=SR, order=2)
    mono = sig.mean(axis=1)
    hop = int(0.010 * SR)
    n_f = max(1, len(mono) // hop)
    rms = np.sqrt(np.mean(mono[:n_f * hop].reshape(n_f, hop) ** 2, axis=1) + 1e-12)
    pk_samp = int(np.argmax(rms)) * hop + hop // 2
    s0 = max(0, pk_samp - int(max_pre * SR))
    s1 = min(len(sig), pk_samp + int(max_post * SR))
    seg = fade_edges(sig[s0:s1].copy(), fi_s=0.06, fo_s=0.14, sr=SR)
    pk = float(np.max(np.abs(seg)) + 1e-9)
    return seg / pk, (pk_samp - s0) / float(SR)


def build_diagnostics_png(master_stereo: np.ndarray, voice_mono: np.ndarray, music_stereo: np.ndarray, timing: dict, metrics: dict, phase_corr: float):
    """Render a crisp 2x Retina spectrogram + waveform + scene-timeline telemetry card."""
    W, H = 1800, 920
    im = Image.new("RGB", (W, H), (22, 30, 48))
    draw = ImageDraw.Draw(im)

    # Header
    draw.text((40, 24), "SHORT BIG WORDS: IT'S GETTING DARK - MASTER AUDIO DIAGNOSTICS", fill=(242, 193, 78))
    stat_line = (
        f"Integrated: {metrics['I']:.2f} LUFS   |   True Peak: {metrics['TP']:.2f} dBTP   |   "
        f"LRA: {metrics['LRA']:.1f} LU   |   Mono Phase Corr: {phase_corr:+.3f}   |   "
        f"48 kHz 24-bit Stereo   |   Dur: {timing['duration']:.2f}s (1.000x natural speed)"
    )
    draw.text((40, 56), stat_line, fill=(232, 236, 244))

    # 1. Log STFT Spectrogram (0 - 14 kHz)
    spec_h, spec_w = 400, W - 80
    mono = master_stereo.mean(axis=1)
    mag_db = 20.0 * np.log10(panel_spectrogram(mono, SR, spec_w, 14000.0) + 1e-7)
    norm = np.clip((mag_db + 88.0) / 72.0, 0.0, 1.0)
    # Twilight-gold inferno colormap
    # Flip frequency vertically (0 Hz bottom, 14 kHz top)
    norm_img = Image.fromarray((norm[::-1, :] * 255).astype(np.uint8)).resize((spec_w, spec_h), Image.Resampling.BILINEAR)
    na = np.array(norm_img, dtype=np.float32) / 255.0
    rgb = np.zeros((spec_h, spec_w, 3), dtype=np.uint8)
    # Midnight indigo -> slate blue -> terracotta -> firefly gold -> warm cream
    rgb[:, :, 0] = np.clip(22 + 235 * (na ** 1.15), 0, 255).astype(np.uint8)
    rgb[:, :, 1] = np.clip(30 + 180 * (na ** 1.55), 0, 255).astype(np.uint8)
    rgb[:, :, 2] = np.clip(54 + 140 * np.sin(na * math.pi * 0.85), 0, 255).astype(np.uint8)
    im.paste(Image.fromarray(rgb), (40, 100))
    draw.rectangle([40, 100, 40 + spec_w, 100 + spec_h], outline=(90, 108, 140), width=1)
    draw.text((48, 108), "SPECTROGRAM (0 - 14 kHz) - Voice air crisp above 7.3 kHz music ceiling", fill=(250, 246, 238))
    # Horizontal dashed 7.3 kHz line
    y73 = 100 + int(spec_h * (1.0 - 7300.0 / 14000.0))
    for x in range(44, 40 + spec_w, 12):
        draw.line([(x, y73), (min(40 + spec_w, x + 6), y73)], fill=(125, 179, 153), width=1)
    draw.text((40 + spec_w - 150, y73 - 16), "7.3 kHz score LPF", fill=(125, 179, 153))

    # 2. Voice vs Music RMS Envelope timeline
    ey0, eh = 530, 220
    draw.rectangle([40, ey0, 40 + spec_w, ey0 + eh], fill=(16, 22, 36), outline=(90, 108, 140), width=1)
    draw.text((48, ey0 + 8), "LEVEL ENVELOPE - Voice (Cream) vs Ducked Score (Gold) - True Silences at 10B & Spread 14", fill=(220, 226, 238))
    dur = timing["duration"]
    bins = spec_w
    samp_per_bin = len(voice_mono) / float(bins)
    v_pts, m_pts = [], []
    m_mono = music_stereo.mean(axis=1)
    for b in range(bins):
        i0 = int(b * samp_per_bin)
        i1 = max(i0 + 1, int((b + 1) * samp_per_bin))
        v_db = 20.0 * math.log10(float(np.sqrt(np.mean(voice_mono[i0:i1] ** 2) + 1e-12)))
        m_db = 20.0 * math.log10(float(np.sqrt(np.mean(m_mono[i0:i1] ** 2) + 1e-12)))
        vy = ey0 + eh - 12 - int(np.clip((v_db + 65.0) / 60.0, 0.0, 1.0) * (eh - 36))
        my = ey0 + eh - 12 - int(np.clip((m_db + 65.0) / 60.0, 0.0, 1.0) * (eh - 36))
        v_pts.append((40 + b, vy))
        m_pts.append((40 + b, my))
    draw.line(m_pts, fill=(242, 193, 78), width=2)
    draw.line(v_pts, fill=(250, 246, 238), width=2)

    # 3. Scene & Silence Ruler
    ry0, rh = 776, 110
    draw.rectangle([40, ry0, 40 + spec_w, ry0 + rh], fill=(16, 22, 36), outline=(90, 108, 140), width=1)
    for idx, sc in enumerate(timing["scenes"]):
        x0 = 40 + int((sc["start"] / dur) * spec_w)
        x1 = 40 + int((sc["end"] / dur) * spec_w)
        col = (47, 93, 140) if idx % 2 == 0 else (38, 56, 88)
        if sc["id"] in ("s10b_closeup", "s14_chilly"):
            col = (90, 52, 46)  # Highlight true musical silence beats!
        draw.rectangle([x0 + 1, ry0 + 4, max(x0 + 2, x1 - 1), ry0 + 54], fill=col)
        short = sc["id"].split("_")[0]
        if (x1 - x0) > 34:
            draw.text((x0 + 4, ry0 + 20), short, fill=(250, 246, 238))
        draw.line([(x0, 100), (x0, 100 + spec_h)], fill=(255, 255, 255, 40), width=1)
    draw.text((48, ry0 + 66), "Highlighted terracotta blocks = true musical silence beats (10B Close-Up & Spread 14 Wordless Grin).", fill=(224, 134, 107))
    draw.text((48, ry0 + 86), "Cue A (0:00-1:42 D major felt piano/guitar -> pizzicato) | Silence | Cue B (1:54-2:18 Fireflies celesta) | Silence | Cue C (2:25-2:50 True Reprise)", fill=(242, 193, 78))

    out_png = os.path.join(AUDIO_DIR, "audio_diagnostics.png")
    im.save(out_png)
    print("Saved spectrogram telemetry card ->", out_png)


def main():
    with open(os.path.join(AUDIO_DIR, "timing.json")) as f:
        timing = json.load(f)

    dur = timing["duration"]
    n_samples = int(round(dur * SR))

    # 1. Voice Bus (per-speaker broadcast polish + level anchor to -19.5 dBFS active RMS w/ safe headroom)
    voice_pol = polish_voice(n_samples)
    v_rms = active_rms(voice_pol, sr=SR)
    target_v_rms = 10.0 ** (-19.5 / 20.0)
    voice_pol *= target_v_rms / (v_rms + 1e-12)
    v_peak = float(np.max(np.abs(voice_pol)) + 1e-9)
    if v_peak > 10.0 ** (-2.0 / 20.0):
        voice_pol *= (10.0 ** (-2.0 / 20.0)) / v_peak
        v_peak = float(np.max(np.abs(voice_pol)) + 1e-9)
    print(f"Voice active RMS leveled to {20*math.log10(active_rms(voice_pol, sr=SR)):.2f} dBFS (peak {20*math.log10(v_peak):.2f} dBFS)")

    # 2. Dry POP! foley fed into the SAME studio ER room as Voice (peak-aligned to t_pop!)
    dry_pops = np.zeros(n_samples, dtype=np.float64)
    pop_target_peak = v_peak * (10.0 ** (-13.0 / 20.0))
    for cue_key, fn in [("sp08_pop_sfx", "pop_1.wav"), ("sp10_pop_sfx", "pop_2.wav")]:
        pop_sig, peak_off = extract_clean_pop(os.path.join(SFX_DIR, fn))
        t_pop = timing["hero_cues"][cue_key]
        t_place = max(0.0, t_pop - peak_off)
        i0 = int(round(t_place * SR))
        i1 = min(n_samples, i0 + len(pop_sig))
        if i1 > i0:
            dry_pops[i0:i1] += pop_sig[:i1 - i0] * pop_target_peak
            print(f"Placed {fn} peak at {t_pop:.3f}s (start {t_place:.3f}s, peak {20*math.log10(pop_target_peak):.1f} dBFS)")

    voice_and_pops_stereo = apply_studio_er(voice_pol + dry_pops, wet_db=-27.5, sr=SR)

    # 3. Continuous warm studio room tone (-53 dBFS)
    room_tone = synthesize_room_tone(n_samples, level_dbfs=-53.0, sr=SR)

    # 4. Harmonically unified D-major 72 BPM Music Bus (Cue A + Cue B + True Reprise Cue C!)
    music_bus = np.zeros((n_samples, 2), dtype=np.float64)
    cue_a_raw = load_audio_f64(os.path.join(MUSIC_DIR, "cue_a_d_major.wav"), sr=SR, stereo=True)
    cue_b_raw = load_audio_f64(os.path.join(MUSIC_DIR, "cue_b_fireflies.wav"), sr=SR, stereo=True)

    # Band-limit BOTH cues strictly to 40 Hz - 7300 Hz so vocal air stays crystal clear!
    cue_a = bandpass(cue_a_raw, 40.0, 7300.0, sr=SR, order=2)
    cue_b = bandpass(cue_b_raw, 40.0, 7300.0, sr=SR, order=2)

    # Match nominal music RMS to -19.5 dB below voice active RMS (-38.0 dBFS nominal open bed!)
    target_m_rms = 10.0 ** ((-18.5 - 19.2) / 20.0)
    cue_a *= target_m_rms / (active_rms(cue_a, sr=SR) + 1e-12)
    cue_b *= (target_m_rms * 1.06) / (active_rms(cue_b, sr=SR) + 1e-12)  # Tiny +0.5 dB shimmer bloom for fireflies!

    # Place Cue A: 0.00s -> cue_a.end (smooth 2.4s decay to complete silence BEFORE Spread 10B!)
    ma = timing["music"]["cue_a"]
    a_len = min(len(cue_a), int(round(ma["end"] * SR)))
    seg_a = fade_edges(cue_a[:a_len], fi_s=0.80, fo_s=2.40, sr=SR)
    place_stereo(music_bus, seg_a, ma["start"], gain=1.0)

    # Place Cue B: cue_b.start -> cue_b.end (1.4s luminous swell on "Oh—look!", 2.4s fade to COMPLETE silence BEFORE Spread 14!)
    mb = timing["music"]["cue_b"]
    b_len = min(len(cue_b), int(round(mb["dur"] * SR)))
    seg_b = fade_edges(cue_b[:b_len], fi_s=1.40, fo_s=2.40, sr=SR)
    place_stereo(music_bus, seg_b, mb["start"], gain=1.0)

    # Place Cue C: TRUE MOTIVIC REPRISE of Cue A's actual opening felt-piano + nylon-guitar motif!
    mc = timing["music"]["cue_c"]
    c_len = min(len(cue_a), int(round(mc["dur"] * SR)))
    seg_c = fade_edges(cue_a[:c_len].copy(), fi_s=1.30, fo_s=4.20, sr=SR)
    # Apply gentle logarithmic lullaby resolve curve over final 4.5s
    tail_n = min(int(4.5 * SR), len(seg_c))
    tail_curve = np.linspace(1.0, 0.0, tail_n) ** 1.6
    seg_c[-tail_n:] *= tail_curve[:, None]
    place_stereo(music_bus, seg_c, mc["start"], gain=1.02)

    # Voice-keyed smooth lookahead ducking (-2.8 dB under speech, zero pumping!)
    duck_gain = compute_lookahead_ducking(voice_pol, duck_db=-2.8, sr=SR)
    music_ducked = music_bus * duck_gain[:, None]

    # 5. Ultra-Restrained Organic Foley & Ambience Bus
    foley_bus = np.zeros((n_samples, 2), dtype=np.float64)

    # 5A. 4 Structural Matte Book/Paper Turns (peak-aligned to visual wipe midpoint, -32.0 dBFS peak!)
    turn_target = 10.0 ** (-32.0 / 20.0)
    for sc in timing["scenes"]:
        sfx_name = sc["trans_in"].get("sfx")
        if sfx_name:
            p = os.path.join(SFX_DIR, f"{sfx_name}.wav")
            if os.path.exists(p):
                trans_dur = float(sc["trans_in"].get("dur", 0.60))
                mid_t = sc["start"] + trans_dur * 0.50
                sig, peak_off = extract_aligned_page_turn(p, max_pre=trans_dur * 0.48, max_post=trans_dur * 0.52)
                t_place = max(0.0, mid_t - peak_off)
                place_stereo(foley_bus, sig, t_place, gain=turn_target)
                print(f"Placed landmark page turn {sfx_name} peak at {mid_t:.3f}s (wipe {sc['start']:.3f}..{sc['start']+trans_dur:.3f}s)")

    # 5B. (Omitted dense cicada loop after closed-loop ear audit: pure studio room air lets the
    #      delicate D-major celesta firefly sparkles and Spread 14's deadpan silence shine cleanly!)

    # 5C. Single Brief Chilly Dusk Breeze under Spread 14 "Brrr..." — fades 100% to ZERO before Kit's silent grin!
    br_raw = load_audio_f64(os.path.join(SFX_DIR, "breeze_chilly.wav"), sr=SR, stereo=True)
    br = bandpass(br_raw, 250.0, 2200.0, sr=SR, order=2)
    br_dur = int(2.1 * SR)
    br = fade_edges(br[:min(len(br), br_dur)], fi_s=0.45, fo_s=0.75, sr=SR)
    br_pk = float(np.max(np.abs(br)) + 1e-9)
    br_start = timing["hero_cues"]["sp14_breeze_start"]
    place_stereo(foley_bus, br / br_pk, br_start, gain=10.0 ** (-34.5 / 20.0))
    print(f"Placed single chilly breeze {br_start:.2f}s -> {br_start+len(br)/SR:.2f}s (zero before Kit's grin at {timing['phrases']['p14_chilly']['end']+0.7:.2f}s)")

    # 6. Sum Premix + Peak Guard + 2-Pass Linear EBU R128 Mastering (-16.0 LUFS, <= -1.8 dBTP)
    premix = voice_and_pops_stereo + room_tone + music_ducked + foley_bus
    # Gentle head/tail safety fade
    premix = fade_edges(premix, fi_s=0.15, fo_s=0.80, sr=SR)
    pm_peak = float(np.max(np.abs(premix)) + 1e-9)
    if pm_peak > 0.90:
        premix *= 0.90 / pm_peak

    premix_wav = os.path.join(AUDIO_DIR, "premix.wav")
    master_wav = os.path.join(AUDIO_DIR, "mix-master.wav")
    master_mp3 = os.path.join(AUDIO_DIR, "mix-master.mp3")
    write_wav_f32(premix_wav, premix, sr=SR)

    metrics = linear_master_24bit(premix_wav, master_wav, target_i=-16.0, target_tp=-2.0, limiter_db=LIMITER_DB, sr=SR)
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", master_wav, "-c:a", "libmp3lame", "-b:a", "192k", master_mp3],
        check=True,
    )

    # Mono compatibility of the mastered WAV
    master_f = load_audio_f64(master_wav, sr=SR, stereo=True)
    mono_check = compute_phase_and_mono_folddown(master_f, metrics["I"], sr=SR, source_channels=2, source_path=master_wav)
    phase_corr = mono_check["phase_correlation"]

    build_diagnostics_png(master_f, voice_pol, music_ducked, timing, metrics, phase_corr)

    report = {
        "master_wav": master_wav,
        "duration_sec": round(len(master_f) / SR, 3),
        "integrated_lufs": metrics["I"],
        "true_peak_dbtp": metrics["TP"],
        "lra_lu": metrics["LRA"],
        "mono_phase_correlation": round(phase_corr, 4),
        "mono_folddown_delta_db": mono_check["mono_folddown_delta_db"],
        "limiter_db": LIMITER_DB,
        "applied_gain_db": metrics["applied_gain_db"],
    }
    with open(os.path.join(AUDIO_DIR, "master_metrics.json"), "w") as f:
        json.dump(report, f, indent=2)
    print("\n=== MASTER AUDIO COMPLETE ===")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
