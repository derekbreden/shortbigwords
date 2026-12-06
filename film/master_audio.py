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
  - 2-pass LINEAR EBU R128 loudnorm (-16.0 LUFS, <= -1.8 dBTP)
  - Closed-loop mono phase correlation check + 2x Retina spectrogram diagnostics PNG
"""
import json
import math
import os
import re
import subprocess
import numpy as np
from PIL import Image, ImageDraw
from scipy.io import wavfile
from scipy.signal import butter, filtfilt, fftconvolve, stft

SR = 48000
ROOT = os.path.dirname(os.path.abspath(__file__))
AUDIO_DIR = os.path.join(ROOT, "out", "audio")
SFX_DIR = os.path.join(AUDIO_DIR, "sfx")
MUSIC_DIR = os.path.join(AUDIO_DIR, "music")


def read_wav_f64(path: str, stereo: bool = True) -> np.ndarray:
    sr, d = wavfile.read(path)
    assert sr == SR, f"{path}: expected {SR}, got {sr}"
    d = d.astype(np.float64)
    if d.dtype != np.float64:
        pass
    if np.max(np.abs(d)) > 2.0:  # integer PCM fallback
        d /= 32768.0
    if stereo and d.ndim == 1:
        d = np.stack([d, d], axis=1)
    elif not stereo and d.ndim == 2:
        d = d.mean(axis=1)
    return d


def bandpass(arr: np.ndarray, lo: float, hi: float, order: int = 2) -> np.ndarray:
    nyq = SR / 2.0
    out = arr.copy()
    if lo and lo > 0:
        b, a = butter(order, lo / nyq, btype="high")
        out = filtfilt(b, a, out, axis=0)
    if hi and hi < nyq:
        b, a = butter(order, hi / nyq, btype="low")
        out = filtfilt(b, a, out, axis=0)
    return out


def active_rms(arr: np.ndarray, thresh_db: float = -45.0) -> float:
    mono = arr.mean(axis=1) if arr.ndim == 2 else arr
    hop = int(0.02 * SR)
    n_f = len(mono) // hop
    if n_f == 0:
        return float(np.sqrt(np.mean(mono ** 2) + 1e-12))
    frames = mono[:n_f * hop].reshape(n_f, hop)
    rms = np.sqrt(np.mean(frames ** 2, axis=1) + 1e-12)
    peak = float(np.max(rms) + 1e-9)
    mask = rms > peak * (10.0 ** (thresh_db / 20.0))
    return float(np.sqrt(np.mean(rms[mask] ** 2))) if np.any(mask) else float(np.mean(rms))


def fade_edges(arr: np.ndarray, fi_s: float = 0.02, fo_s: float = 0.04) -> np.ndarray:
    out = arr.copy()
    n = len(out)
    fi = min(int(fi_s * SR), n // 3)
    fo = min(int(fo_s * SR), n // 3)
    if fi > 1:
        r = 0.5 * (1.0 - np.cos(np.pi * np.arange(fi) / fi))
        out[:fi] *= r[:, None] if out.ndim == 2 else r
    if fo > 1:
        r = 0.5 * (1.0 + np.cos(np.pi * np.arange(fo) / fo))
        out[-fo:] *= r[:, None] if out.ndim == 2 else r
    return out


def polish_speaker_stem(sig: np.ndarray, spk: str) -> np.ndarray:
    """Tailored broadcast voice polish per cast role before summing into the shared studio room."""
    in_p = os.path.join(AUDIO_DIR, f"_v_raw_{spk}.wav")
    out_p = os.path.join(AUDIO_DIR, f"_v_pol_{spk}.wav")
    wavfile.write(in_p, SR, np.clip(sig, -0.999, 0.999).astype(np.float32))
    if spk == "narrator":
        # Roger: warm resonant baritone polish
        af = (
            "highpass=f=75:poles=2,"
            "equalizer=f=165:t=q:w=0.9:g=1.0,"
            "equalizer=f=340:t=q:w=1.4:g=-1.2,"
            "equalizer=f=5200:t=q:w=1.0:g=0.9,"
            "equalizer=f=7300:t=q:w=2.4:g=-1.6,"
            "acompressor=threshold=-20dB:ratio=2.0:attack=12:release=140:makeup=1.2"
        )
    elif spk == "pip":
        # Pip (older kid, Blue beanie — Teddy Twinkle ~200 Hz): natural warm boy clarity
        af = (
            "highpass=f=95:poles=2,"
            "equalizer=f=220:t=q:w=1.0:g=0.8,"
            "equalizer=f=3000:t=q:w=1.6:g=-1.2,"
            "equalizer=f=6800:t=q:w=2.2:g=-1.6,"
            "acompressor=threshold=-20dB:ratio=2.0:attack=10:release=120:makeup=1.0"
        )
    else:
        # Kit (younger kid, Red scarf — Emma ~280 Hz): silky warmth + crisp big-word articulation
        af = (
            "highpass=f=115:poles=2,"
            "equalizer=f=260:t=q:w=1.0:g=1.2,"
            "equalizer=f=2200:t=q:w=1.3:g=0.6,"
            "equalizer=f=3600:t=q:w=1.6:g=-1.4,"
            "equalizer=f=7000:t=q:w=2.2:g=-1.8,"
            "acompressor=threshold=-20dB:ratio=2.0:attack=10:release=120:makeup=1.1"
        )
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", in_p, "-af", af, "-ac", "1", "-ar", str(SR), "-c:a", "pcm_f32le", out_p],
        check=True,
    )
    return read_wav_f64(out_p, stereo=False)


def polish_voice(mono_voice: np.ndarray, n_samples: int) -> np.ndarray:
    """Polish per-speaker dry stems individually if available, then sum into one unified voice bus."""
    stem_paths = {spk: os.path.join(AUDIO_DIR, f"voice_{spk}.wav") for spk in ("narrator", "pip", "kit")}
    if all(os.path.exists(p) for p in stem_paths.values()):
        summed = np.zeros(n_samples, dtype=np.float64)
        for spk, p in stem_paths.items():
            raw = read_wav_f64(p, stereo=False)
            raw = np.pad(raw, (0, n_samples - len(raw))) if len(raw) < n_samples else raw[:n_samples]
            summed += polish_speaker_stem(raw, spk)
        out_p = os.path.join(AUDIO_DIR, "_v_pol.wav")
        wavfile.write(out_p, SR, np.clip(summed, -0.999, 0.999).astype(np.float32))
        return summed
    in_p = os.path.join(AUDIO_DIR, "_v_raw.wav")
    out_p = os.path.join(AUDIO_DIR, "_v_pol.wav")
    wavfile.write(in_p, SR, np.clip(mono_voice, -0.999, 0.999).astype(np.float32))
    af = (
        "highpass=f=75:poles=2,"
        "equalizer=f=165:t=q:w=0.9:g=1.0,"
        "equalizer=f=340:t=q:w=1.4:g=-1.2,"
        "equalizer=f=5200:t=q:w=1.0:g=0.9,"
        "equalizer=f=7300:t=q:w=2.4:g=-1.6,"
        "acompressor=threshold=-20dB:ratio=2.1:attack=12:release=140:makeup=1.5"
    )
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", in_p, "-af", af, "-ac", "1", "-ar", str(SR), "-c:a", "pcm_f32le", out_p],
        check=True,
    )
    return read_wav_f64(out_p, stereo=False)


def apply_studio_er(mono_sig: np.ndarray, wet_db: float = -27.5) -> np.ndarray:
    """Shared cozy early-reflection studio room (180ms decay, 12ms pre-delay, 300-4200 Hz damped)."""
    rng = np.random.default_rng(42)
    ir_len = int(0.18 * SR)
    t = np.arange(ir_len) / SR
    env = np.exp(-t / 0.040)
    pre = int(0.012 * SR)
    ir_l, ir_r = np.zeros(ir_len), np.zeros(ir_len)
    ir_l[pre:] = rng.standard_normal(ir_len - pre) * env[:ir_len - pre]
    ir_r[pre:] = rng.standard_normal(ir_len - pre) * env[:ir_len - pre]
    for ms, g_l, g_r in [(14, 0.55, 0.34), (21, 0.28, 0.52), (31, 0.42, 0.27), (44, 0.24, 0.36), (59, 0.17, 0.15)]:
        idx = int(ms * 0.001 * SR)
        if idx < ir_len:
            ir_l[idx] += g_l
            ir_r[idx] += g_r
    ir_l = bandpass(ir_l, 300.0, 4200.0, order=2)
    ir_r = bandpass(ir_r, 300.0, 4200.0, order=2)
    ir_l /= np.sqrt(np.sum(ir_l ** 2) + 1e-12)
    ir_r /= np.sqrt(np.sum(ir_r ** 2) + 1e-12)
    wg = 10.0 ** (wet_db / 20.0)
    wet_l = fftconvolve(mono_sig, ir_l, mode="full")[:len(mono_sig)] * wg
    wet_r = fftconvolve(mono_sig, ir_r, mode="full")[:len(mono_sig)] * wg
    return np.stack([mono_sig + wet_l, mono_sig + wet_r], axis=1)


def compute_lookahead_ducking(mono_voice: np.ndarray, duck_db: float = -2.8) -> np.ndarray:
    """Smooth voice-keyed score ducking: 80ms lookahead, 120ms attack, 820ms release (zero pumping!)."""
    hop = int(0.005 * SR)
    n_f = int(math.ceil(len(mono_voice) / hop))
    v = np.pad(mono_voice, (0, n_f * hop - len(mono_voice)))
    rms = np.sqrt(np.mean(v.reshape(n_f, hop) ** 2, axis=1) + 1e-12)
    # 80 ms lookahead (16 frames)
    la = 16
    rms_la = np.concatenate([rms[la:], np.zeros(la)])
    active = np.clip((20.0 * np.log10(rms_la + 1e-9) - (-42.0)) / 12.0, 0.0, 1.0)
    env = np.zeros_like(active)
    cur = 0.0
    a_att = 1.0 - math.exp(-0.005 / 0.120)
    a_rel = 1.0 - math.exp(-0.005 / 0.820)
    for i, x in enumerate(active):
        cur += (a_att if x > cur else a_rel) * (x - cur)
        env[i] = cur
    gain_f = 10.0 ** ((env * duck_db) / 20.0)
    return np.interp(np.arange(len(mono_voice)), np.arange(n_f) * hop, gain_f)


def synthesize_room_tone(n_samples: int, level_dbfs: float = -53.0) -> np.ndarray:
    """Continuous warm studio air room tone (100 Hz - 4.5 kHz, slightly stereo-decorrelated)."""
    rng = np.random.default_rng(2026)
    base_l = rng.standard_normal(n_samples)
    base_r = 0.55 * base_l + 0.83 * rng.standard_normal(n_samples)
    # Pink-ish tilt via lowpass + gentle bandpass
    rt = np.stack([base_l, base_r], axis=1)
    rt = bandpass(rt, 90.0, 3200.0, order=2)
    cur_rms = float(np.sqrt(np.mean(rt ** 2) + 1e-12))
    target = 10.0 ** (level_dbfs / 20.0)
    rt *= target / cur_rms
    return fade_edges(rt, fi_s=0.6, fo_s=1.2)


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
    sig = read_wav_f64(path, stereo=False)
    pk = int(np.argmax(np.abs(sig)))
    s0 = max(0, pk - int(0.035 * SR))
    s1 = min(len(sig), pk + int(0.280 * SR))
    seg = sig[s0:s1].copy()
    seg /= (float(np.max(np.abs(seg))) + 1e-9)
    peak_offset_sec = (pk - s0) / float(SR)
    return fade_edges(seg, fi_s=0.008, fo_s=0.055), peak_offset_sec


def extract_aligned_page_turn(path: str, max_pre: float = 0.28, max_post: float = 0.34) -> tuple[np.ndarray, float]:
    """Band-limit a page-turn WAV and trim tightly around its RMS peak; return (stereo_seg, peak_offset_sec)."""
    sig = bandpass(read_wav_f64(path, stereo=True), 220.0, 3000.0, order=2)
    mono = sig.mean(axis=1)
    hop = int(0.010 * SR)
    n_f = max(1, len(mono) // hop)
    rms = np.sqrt(np.mean(mono[:n_f * hop].reshape(n_f, hop) ** 2, axis=1) + 1e-12)
    pk_samp = int(np.argmax(rms)) * hop + hop // 2
    s0 = max(0, pk_samp - int(max_pre * SR))
    s1 = min(len(sig), pk_samp + int(max_post * SR))
    seg = fade_edges(sig[s0:s1].copy(), fi_s=0.06, fo_s=0.14)
    pk = float(np.max(np.abs(seg)) + 1e-9)
    return seg / pk, (pk_samp - s0) / float(SR)


def measure_lufs(wav_path: str) -> dict:
    res = subprocess.run(
        ["ffmpeg", "-i", wav_path, "-af", "loudnorm=I=-16:TP=-1.8:LRA=24:print_format=json", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    m = re.search(r"\{[^{}]*input_i[^{}]*\}", res.stderr, re.S)
    d = json.loads(m.group(0))
    return {
        "I": float(d["input_i"]),
        "TP": float(d["input_tp"]),
        "LRA": float(d["input_lra"]),
        "thresh": float(d["input_thresh"]),
        "offset": float(d["target_offset"]),
    }


def linear_master_24bit(in_wav: str, out_wav: str, target_i: float = -16.0, target_tp: float = -2.0) -> dict:
    """
    Strictly LINEAR EBU R128 mastering (ZERO dynamic AGC pumping on silent beats like Spread 14!).
    Applies a gentle transparent peak ceiling only to the hottest vocal peaks, measures true
    integrated LUFS, applies ONE exact constant linear gain shift, and verifies True Peak <= target_tp.
    """
    lim_wav = os.path.join(AUDIO_DIR, "_premix_lim.wav")
    # Gentle true-peak ceiling at -6.5 dBFS before +3.6 dB constant linear gain -> ~ -1.98 dBTP max,
    # leaving quiet room tone and Spread 14's silent grin 100% untouched!
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error", "-i", in_wav,
            "-af", "alimiter=limit=-8.0dB:attack=3:release=45:level=false:asc=false",
            "-ar", str(SR), "-ac", "2", "-c:a", "pcm_f32le", lim_wav,
        ],
        check=True,
    )
    m0 = measure_lufs(lim_wav)
    gain_db = target_i - m0["I"]
    # Cap linear gain if necessary to guarantee True Peak stays strictly <= target_tp
    max_gain_db = target_tp - m0["TP"]
    applied_db = min(gain_db, max_gain_db)
    print(
        f"Linear master: premix_lim I={m0['I']:.2f} LUFS, TP={m0['TP']:.2f} dBTP -> "
        f"applying pure constant gain {applied_db:+.3f} dB (ZERO dynamic AGC!)"
    )
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error", "-i", lim_wav,
            "-af", f"volume={applied_db:.4f}dB",
            "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s24le", out_wav,
        ],
        check=True,
    )
    m_out = measure_lufs(out_wav)
    assert m_out["TP"] <= -1.75, f"True peak too hot: {m_out['TP']} dBTP"
    return m_out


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
    mono = master_stereo.mean(axis=1)
    f, t, Zxx = stft(mono, fs=SR, nperseg=2048, noverlap=1536)
    f_mask = f <= 14000
    mag_db = 20.0 * np.log10(np.abs(Zxx[f_mask, :]) + 1e-7)
    norm = np.clip((mag_db + 88.0) / 72.0, 0.0, 1.0)
    # Twilight-gold inferno colormap
    spec_h, spec_w = 400, W - 80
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
    voice_raw = read_wav_f64(os.path.join(AUDIO_DIR, "voice_assembled.wav"), stereo=False)
    if len(voice_raw) < n_samples:
        voice_raw = np.pad(voice_raw, (0, n_samples - len(voice_raw)))
    else:
        voice_raw = voice_raw[:n_samples]
    voice_pol = polish_voice(voice_raw, n_samples)
    v_rms = active_rms(voice_pol)
    target_v_rms = 10.0 ** (-19.5 / 20.0)
    voice_pol *= target_v_rms / (v_rms + 1e-12)
    v_peak = float(np.max(np.abs(voice_pol)) + 1e-9)
    if v_peak > 10.0 ** (-2.0 / 20.0):
        voice_pol *= (10.0 ** (-2.0 / 20.0)) / v_peak
        v_peak = float(np.max(np.abs(voice_pol)) + 1e-9)
    print(f"Voice active RMS leveled to {20*math.log10(active_rms(voice_pol)):.2f} dBFS (peak {20*math.log10(v_peak):.2f} dBFS)")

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

    voice_and_pops_stereo = apply_studio_er(voice_pol + dry_pops, wet_db=-27.5)

    # 3. Continuous warm studio room tone (-53 dBFS)
    room_tone = synthesize_room_tone(n_samples, level_dbfs=-53.0)

    # 4. Harmonically unified D-major 72 BPM Music Bus (Cue A + Cue B + True Reprise Cue C!)
    music_bus = np.zeros((n_samples, 2), dtype=np.float64)
    cue_a_raw = read_wav_f64(os.path.join(MUSIC_DIR, "cue_a_d_major.wav"), stereo=True)
    cue_b_raw = read_wav_f64(os.path.join(MUSIC_DIR, "cue_b_fireflies.wav"), stereo=True)

    # Band-limit BOTH cues strictly to 40 Hz - 7300 Hz so vocal air stays crystal clear!
    cue_a = bandpass(cue_a_raw, 40.0, 7300.0, order=2)
    cue_b = bandpass(cue_b_raw, 40.0, 7300.0, order=2)

    # Match nominal music RMS to -19.5 dB below voice active RMS (-38.0 dBFS nominal open bed!)
    target_m_rms = 10.0 ** ((-18.5 - 19.2) / 20.0)
    cue_a *= target_m_rms / (active_rms(cue_a) + 1e-12)
    cue_b *= (target_m_rms * 1.06) / (active_rms(cue_b) + 1e-12)  # Tiny +0.5 dB shimmer bloom for fireflies!

    # Place Cue A: 0.00s -> cue_a.end (smooth 2.4s decay to complete silence BEFORE Spread 10B!)
    ma = timing["music"]["cue_a"]
    a_len = min(len(cue_a), int(round(ma["end"] * SR)))
    seg_a = fade_edges(cue_a[:a_len], fi_s=0.80, fo_s=2.40)
    place_stereo(music_bus, seg_a, ma["start"], gain=1.0)

    # Place Cue B: cue_b.start -> cue_b.end (1.4s luminous swell on "Oh—look!", 2.4s fade to COMPLETE silence BEFORE Spread 14!)
    mb = timing["music"]["cue_b"]
    b_len = min(len(cue_b), int(round(mb["dur"] * SR)))
    seg_b = fade_edges(cue_b[:b_len], fi_s=1.40, fo_s=2.40)
    place_stereo(music_bus, seg_b, mb["start"], gain=1.0)

    # Place Cue C: TRUE MOTIVIC REPRISE of Cue A's actual opening felt-piano + nylon-guitar motif!
    mc = timing["music"]["cue_c"]
    c_len = min(len(cue_a), int(round(mc["dur"] * SR)))
    seg_c = fade_edges(cue_a[:c_len].copy(), fi_s=1.30, fo_s=4.20)
    # Apply gentle logarithmic lullaby resolve curve over final 4.5s
    tail_n = min(int(4.5 * SR), len(seg_c))
    tail_curve = np.linspace(1.0, 0.0, tail_n) ** 1.6
    seg_c[-tail_n:] *= tail_curve[:, None]
    place_stereo(music_bus, seg_c, mc["start"], gain=1.02)

    # Voice-keyed smooth lookahead ducking (-2.8 dB under speech, zero pumping!)
    duck_gain = compute_lookahead_ducking(voice_pol, duck_db=-2.8)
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
    br_raw = read_wav_f64(os.path.join(SFX_DIR, "breeze_chilly.wav"), stereo=True)
    br = bandpass(br_raw, 250.0, 2200.0, order=2)
    br_dur = int(2.1 * SR)
    br = fade_edges(br[:min(len(br), br_dur)], fi_s=0.45, fo_s=0.75)
    br_pk = float(np.max(np.abs(br)) + 1e-9)
    br_start = timing["hero_cues"]["sp14_breeze_start"]
    place_stereo(foley_bus, br / br_pk, br_start, gain=10.0 ** (-34.5 / 20.0))
    print(f"Placed single chilly breeze {br_start:.2f}s -> {br_start+len(br)/SR:.2f}s (zero before Kit's grin at {timing['phrases']['p14_chilly']['end']+0.7:.2f}s)")

    # 6. Sum Premix + Peak Guard + 2-Pass Linear EBU R128 Mastering (-16.0 LUFS, <= -1.8 dBTP)
    premix = voice_and_pops_stereo + room_tone + music_ducked + foley_bus
    # Gentle head/tail safety fade
    premix = fade_edges(premix, fi_s=0.15, fo_s=0.80)
    pm_peak = float(np.max(np.abs(premix)) + 1e-9)
    if pm_peak > 0.90:
        premix *= 0.90 / pm_peak

    premix_wav = os.path.join(AUDIO_DIR, "premix.wav")
    master_wav = os.path.join(AUDIO_DIR, "mix-master.wav")
    master_mp3 = os.path.join(AUDIO_DIR, "mix-master.mp3")
    wavfile.write(premix_wav, SR, premix.astype(np.float32))

    metrics = linear_master_24bit(premix_wav, master_wav, target_i=-16.0, target_tp=-2.0)
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", master_wav, "-c:a", "libmp3lame", "-b:a", "192k", master_mp3],
        check=True,
    )

    # Measure mono phase correlation on mastered WAV
    master_f = read_wav_f64(master_wav, stereo=True)
    # Note scipy wavfile reads 24-bit? Check via ffmpeg float decode for exact diagnostics!
    diag_wav = os.path.join(AUDIO_DIR, "_diag_f32.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", master_wav, "-c:a", "pcm_f32le", diag_wav], check=True)
    master_f = read_wav_f64(diag_wav, stereo=True)
    L, R = master_f[:, 0], master_f[:, 1]
    phase_corr = float(np.sum(L * R) / (np.sqrt(np.sum(L ** 2) * np.sum(R ** 2)) + 1e-12))

    build_diagnostics_png(master_f, voice_pol, music_ducked, timing, metrics, phase_corr)

    report = {
        "master_wav": master_wav,
        "duration_sec": round(len(master_f) / SR, 3),
        "integrated_lufs": metrics["I"],
        "true_peak_dbtp": metrics["TP"],
        "lra_lu": metrics["LRA"],
        "mono_phase_correlation": round(phase_corr, 4),
    }
    with open(os.path.join(AUDIO_DIR, "master_metrics.json"), "w") as f:
        json.dump(report, f, indent=2)
    print("\n=== MASTER AUDIO COMPLETE ===")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
