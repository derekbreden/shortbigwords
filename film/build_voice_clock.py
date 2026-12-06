#!/usr/bin/env python3
"""
Audio-First Master Clock Builder for "Short Big Words: It's Getting Dark"
(3-Voice Multi-Speaker Cast: Roger as Narrator, Emma as Pip, Teddy as Kit).

Slices every canonical phrase from our ear-locked ElevenLabs eleven_v4
(/v1/text-to-dialogue/with-timestamps) 48 kHz float32 WAV takes using exact
Whisper word indices + dual-threshold acoustic silence-valley guards
(-46 dB post-word speech-end + -54 dB / 140 ms tail pad + cosine fades,
ZERO time-stretching).

Calibrates per-speaker nominal active loudness (so Narrator, Pip, and Kit sit
together on one balanced studio soundstage) with bounded gentle per-phrase
micro-leveling, spaces phrases with child-comprehension pauses, and exports:
  - film/out/audio/voice_assembled.wav  (48 kHz mono float32)
  - film/out/audio/voice_narrator.wav   (per-speaker dry stem for custom EQ)
  - film/out/audio/voice_pip.wav
  - film/out/audio/voice_kit.wav
  - film/out/audio/voice_assembled.mp3  (192k ear-check preview)
  - film/out/audio/timing.json          (exact master clock for music & 30 fps picture)
  - film/out/audio/film.srt & film.vtt  (accessible sidecar captions)
"""
import json
import math
import os
import subprocess
import numpy as np
from scipy.io import wavfile

SR = 48000
FPS = 30
ROOT = os.path.dirname(os.path.abspath(__file__))
AUDIO_DIR = os.path.join(ROOT, "out", "audio")
TAKES_DIR = os.path.join(AUDIO_DIR, "takes_cast")
os.makedirs(AUDIO_DIR, exist_ok=True)

# Expressive soft / whisper / SFX target offsets relative to conversational anchor (-21.5 dBFS)
SOFT_TARGET_OFFSETS_DB = {
    "p02_badoink": -6.0,
    "p08_pop":     -4.0,
    "p10_pop":     -4.0,
    "p08_phew":    -4.5,
    "p11_ohlook":  -2.2,
    "p14_chilly":  -2.2,
}

_TAKE_CACHE: dict[str, tuple[np.ndarray, list[dict], dict]] = {}


def load_take(name: str) -> tuple[np.ndarray, list[dict], dict]:
    if name not in _TAKE_CACHE:
        sr, data = wavfile.read(os.path.join(TAKES_DIR, f"{name}.wav"))
        assert sr == SR, f"Expected {SR}, got {sr}"
        if data.ndim > 1:
            data = data.mean(axis=1)
        with open(os.path.join(TAKES_DIR, f"{name}.json")) as f:
            wjson = json.load(f)
        words = [w for seg in wjson["segments"] for w in seg.get("words", [])]
        with open(os.path.join(TAKES_DIR, f"{name}.meta.json")) as f:
            meta = json.load(f)
        _TAKE_CACHE[name] = (data.astype(np.float64), words, meta)
    return _TAKE_CACHE[name]


def find_post_word_silence(audio: np.ndarray, end_i: float, start_next: float) -> int:
    """Walk forward from end_i until 12 ms RMS falls below -44 dB rel local peak (protects /s/ /f/ /t/ /p/ tails)."""
    i_s = max(0, int((end_i - 0.18) * SR))
    i_e = min(len(audio), int((start_next + 0.04) * SR))
    loc_peak = float(np.max(np.abs(audio[i_s:i_e])) + 1e-9)
    thresh = loc_peak * (10.0 ** (-44.0 / 20.0))
    win = int(0.012 * SR)
    step = int(0.003 * SR)
    p = max(0, int(end_i * SR))
    limit = min(len(audio) - win, int((start_next - 0.020) * SR))
    while p < limit:
        rms = float(np.sqrt(np.mean(audio[p:p + win] ** 2) + 1e-12))
        if rms < thresh:
            return p + win // 2
        p += step
    return max(int(end_i * SR), limit)


def find_quiet_cut(audio: np.ndarray, t_low: float, t_high: float, prefer: str = "mid") -> int:
    i0 = max(0, int(round(t_low * SR)))
    i1 = min(len(audio), int(round(t_high * SR)))
    if i1 <= i0 + 64:
        return int(0.5 * (i0 + i1))
    seg = audio[i0:i1]
    win = int(0.012 * SR)
    step = int(0.002 * SR)
    best_idx = i0 + len(seg) // 2
    best_val = 1e9
    for off in range(0, max(1, len(seg) - win), step):
        rms = float(np.sqrt(np.mean(seg[off:off + win] ** 2) + 1e-12))
        frac = off / max(1, len(seg) - win)
        if prefer == "left":
            bias = 1.0 + 0.15 * frac
        elif prefer == "right":
            bias = 1.0 + 0.15 * (1.0 - frac)
        else:
            bias = 1.0 + 0.15 * abs(frac - 0.5)
        if rms * bias < best_val:
            best_val = rms * bias
            best_idx = i0 + off + win // 2
    return best_idx


def measure_active_rms_db(seg: np.ndarray) -> float:
    n_fft = 1024
    hop = int(0.010 * SR)
    if len(seg) < n_fft:
        return 20.0 * math.log10(float(np.sqrt(np.mean(seg ** 2) + 1e-12)))
    n_f = max(1, (len(seg) - n_fft) // hop + 1)
    rms = np.array([math.sqrt(float(np.mean(seg[k * hop:k * hop + n_fft] ** 2) + 1e-12)) for k in range(n_f)])
    mx = float(np.max(rms) + 1e-12)
    thresh = max(10.0 ** (-48.0 / 20.0), mx * (10.0 ** (-22.0 / 20.0)))
    mask = rms >= thresh
    if not np.any(mask):
        mask = rms >= mx * 0.25
    return 20.0 * math.log10(float(np.sqrt(np.mean(rms[mask] ** 2) + 1e-12)))


def slice_take_phrases(take_name: str, specs: list[dict]) -> dict[str, dict]:
    """
    Slice ordered phrases from a take cleanly at acoustic RMS valleys between
    Whisper word spans (never clipping plosives, fricatives, or adjacent turns).
    Specs may include `_skip: True` warmup spans so neighbor cuts stay exact.
    """
    audio, words, _ = load_take(take_name)
    n = len(audio)
    cuts = [max(0, int((float(words[specs[0]["ws"]]["start"]) - 0.20) * SR))]
    for i in range(len(specs) - 1):
        if specs[i].get("cut_after_sec") is not None:
            cuts.append(int(round(specs[i]["cut_after_sec"] * SR)))
            continue
        end_i = float(words[specs[i]["we"]]["end"])
        start_next = float(words[specs[i + 1]["ws"]]["start"])
        # Guard against Whisper attaching leading silence onto the next word (zero-gap bug):
        # if gap < 80ms, search forward across the next word's span for the true silence valley!
        if start_next - end_i < 0.08:
            search_hi = min(len(audio) / SR - 0.05, float(words[specs[i + 1]["ws"]]["end"]) - 0.04)
            cut = find_quiet_cut(audio, end_i, max(end_i + 0.04, search_hi), prefer="mid")
        else:
            true_end_samp = find_post_word_silence(audio, end_i, start_next)
            true_end_t = true_end_samp / SR
            if specs[i + 1].get("keep_breath") and (start_next - true_end_t) > 0.12:
                cut = find_quiet_cut(audio, true_end_t + 0.015, min(true_end_t + 0.22, start_next - 0.03), prefer="left")
            else:
                t_lo = min(true_end_t + 0.02, start_next - 0.02)
                t_hi = max(t_lo + 0.01, start_next - 0.025)
                cut = find_quiet_cut(audio, t_lo, t_hi, prefer="mid") if t_hi > t_lo + 0.015 else true_end_samp
        # Hard guard: never allow a hot cut inside a spoken word (> -48 dBFS RMS)!
        if not specs[i].get("_skip") and not specs[i + 1].get("_skip"):
            c_win = audio[max(0, cut - int(0.020 * SR)):min(n, cut + int(0.020 * SR))]
            c_rms_db = 20.0 * math.log10(float(np.sqrt(np.mean(c_win ** 2)) + 1e-12))
            assert c_rms_db <= -48.0, (
                f"Hot cut detected in {take_name} between {specs[i]['id']} and {specs[i+1]['id']} "
                f"at {cut/SR:.3f}s (RMS={c_rms_db:.1f} dB)"
            )
        cuts.append(cut)
    last_end = specs[-1].get("end_sec")
    cuts.append(min(n, int(round((last_end if last_end is not None else (float(words[specs[-1]["we"]]["end"]) + 0.55)) * SR))))

    out = {}
    for i, sp in enumerate(specs):
        if sp.get("_skip"):
            continue
        c0, c1 = cuts[i], cuts[i + 1]
        if sp.get("start_sec") is not None:
            c0 = int(round(sp["start_sec"] * SR))
        if sp.get("end_sec") is not None:
            c1 = int(round(sp["end_sec"] * SR))
        if c1 <= c0:
            c1 = min(n, c0 + int(0.1 * SR))
        seg = audio[c0:c1].copy()
        abs_seg = np.abs(seg)
        peak = float(np.max(abs_seg) + 1e-9)
        keep_b = sp.get("keep_breath", False)
        thresh_s = peak * (10.0 ** ((-54.0 if keep_b else -46.0) / 20.0))
        thresh_e = peak * (10.0 ** (-56.0 / 20.0))
        above_s = np.where(abs_seg > thresh_s)[0]
        above_e = np.where(abs_seg > thresh_e)[0]
        if len(above_s) > 0 and len(above_e) > 0:
            lead_pad = int((0.055 if keep_b else 0.040) * SR)
            tail_pad = int(0.145 * SR)
            trim_s = max(0, int(above_s[0]) - lead_pad)
            trim_e = min(len(seg), int(above_e[-1]) + tail_pad)
            seg = seg[trim_s:trim_e]
            c0 += trim_s
            c1 = c0 + len(seg)
        if keep_b:
            max_lead = int(0.65 * SR)
            w_samp = int(float(words[sp["ws"]]["start"]) * SR) - c0
            if w_samp > max_lead:
                drop = w_samp - max_lead
                seg = seg[drop:]
                c0 += drop

        fi = min(int(0.016 * SR), len(seg) // 5)
        fo = min(int(0.028 * SR), len(seg) // 5)
        if fi > 1:
            seg[:fi] *= 0.5 * (1.0 - np.cos(np.pi * np.arange(fi) / fi))
        if fo > 1:
            seg[-fo:] *= 0.5 * (1.0 + np.cos(np.pi * np.arange(fo) / fo))

        src_start = c0 / SR
        rel_words = []
        for wi in range(sp["ws"], sp["we"] + 1):
            ws_t = max(0.0, float(words[wi]["start"]) - src_start)
            we_t = min(len(seg) / SR, max(ws_t + 0.04, float(words[wi]["end"]) - src_start))
            rel_words.append({"word": words[wi]["word"].strip(), "start": round(ws_t, 4), "end": round(we_t, 4)})

        a_rel = np.abs(seg)
        ab40 = np.where(a_rel > float(np.max(a_rel) + 1e-9) * (10.0 ** (-40.0 / 20.0)))[0]
        true_w_off = (int(ab40[0]) / SR) if len(ab40) > 0 else max(0.0, float(words[sp["ws"]]["start"]) - src_start)
        true_w_end = (int(ab40[-1]) / SR) if len(ab40) > 0 else (len(seg) / SR)

        out[sp["id"]] = {
            "id": sp["id"],
            "canon": sp["canon"],
            "speaker": sp["speaker"],
            "take": take_name,
            "clip": seg,
            "dur": len(seg) / SR,
            "word_offset": true_w_off,
            "speech_dur": max(0.08, true_w_end - true_w_off),
            "rel_words": rel_words,
            "raw_rms_db": round(measure_active_rms_db(seg), 2),
        }
    return out


def calibrate_and_level_clips(clips: dict[str, dict], target_anchor_db: float = -21.5):
    """
    Match each cast member's conversational median active RMS to `target_anchor_db`,
    gently tame extreme conversational outliers (beyond +-1.5 dB), and place soft
    storytelling beats (b'doink, Pop!, Phew!, Oh-look, Brrr) at deliberate offsets.
    """
    by_spk: dict[str, list[float]] = {}
    for pid, c in clips.items():
        if pid not in SOFT_TARGET_OFFSETS_DB:
            by_spk.setdefault(c["speaker"], []).append(c["raw_rms_db"])

    spk_gains = {}
    for spk, vals in by_spk.items():
        med = float(np.median(vals))
        spk_gains[spk] = round(target_anchor_db - med, 2)
        print(f"Speaker nominal calibration: {spk:9s} raw_med={med:6.2f} dB -> gain {spk_gains[spk]:+5.2f} dB")

    for pid, c in clips.items():
        spk = c["speaker"]
        base_g = spk_gains[spk]
        after_spk_db = c["raw_rms_db"] + base_g
        if pid in SOFT_TARGET_OFFSETS_DB:
            desired_db = target_anchor_db + SOFT_TARGET_OFFSETS_DB[pid]
            extra_g = float(np.clip(desired_db - after_spk_db, -4.0, 12.0))
        else:
            err = after_spk_db - target_anchor_db
            if abs(err) <= 1.4:
                extra_g = 0.0
            else:
                target_err = math.copysign(1.4 + 0.25 * (abs(err) - 1.4), err)
                extra_g = float(np.clip(target_err - err, -5.0, 5.0))
        total_g_db = base_g + extra_g
        seg = c["clip"] * (10.0 ** (total_g_db / 20.0))
        pk = float(np.max(np.abs(seg)) + 1e-9)
        if pk > 10.0 ** (-3.0 / 20.0):
            seg *= (10.0 ** (-3.0 / 20.0)) / pk
        c["clip"] = seg
        c["applied_gain_db"] = round(total_g_db, 2)
        c["leveled_rms_db"] = round(measure_active_rms_db(seg), 2)


def format_srt_ts(t: float) -> str:
    ms = int(round(max(0.0, t) * 1000))
    h, rem = divmod(ms, 3600000)
    m, rem = divmod(rem, 60000)
    s, ms = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def format_vtt_ts(t: float) -> str:
    return format_srt_ts(t).replace(",", ".")


def main():
    # =========================================================================
    # EXACT WHISPER WORD-INDEX SLICES FROM LOCKED MULTI-VOICE TAKES + PICKUPS
    # =========================================================================
    a1 = slice_take_phrases("act1_t1", [
        {"id": "_warmup1",        "ws": 0,  "we": 4,  "_skip": True},
        {"id": "p01_title",       "ws": 5,  "we": 7,  "speaker": "narrator", "canon": "It's Getting Dark.", "cut_after_sec": 3.18},
        {"id": "p01_author",      "ws": 8,  "we": 10, "speaker": "narrator", "canon": "By Derek Bredensteiner."},
        {"id": "p01_dedication",  "ws": 11, "we": 16, "speaker": "narrator", "canon": "For Elliott — who asks good questions.", "keep_breath": True},
        {"id": "_skip_outloud",   "ws": 17, "we": 23, "_skip": True},
        {"id": "_skip_catch",     "ws": 24, "we": 24, "_skip": True, "cut_after_sec": 10.80},
        {"id": "p02_inside",      "ws": 25, "we": 30, "speaker": "narrator", "canon": "Some things stay inside our heads."},
        {"id": "p02_likethis",    "ws": 31, "we": 32, "speaker": "narrator", "canon": "Like this..."},
        {"id": "p02_badoink",     "ws": 33, "we": 40, "speaker": "narrator", "canon": "B'doink... b'doink... b'doink.", "keep_breath": True},
        {"id": "_skip_dark",      "ws": 41, "we": 43, "_skip": True},
        {"id": "p03_q_pip",       "ws": 44, "we": 49, "speaker": "narrator", "canon": "And what's he thinking about there?"},
        {"id": "p03_a_sunset",    "ws": 50, "we": 52, "speaker": "narrator", "canon": "It's a sunset."},
        {"id": "p03_q_kit",       "ws": 53, "we": 58, "speaker": "narrator", "canon": "And what's this guy thinking about?"},
        {"id": "_skip_house",     "ws": 59, "we": 62, "_skip": True},
        {"id": "p04_his_house",   "ws": 63, "we": 66, "speaker": "narrator", "canon": "Maybe it's his house."},
        {"id": "p04_q_doing",     "ws": 67, "we": 69, "speaker": "narrator", "canon": "What's he doing?"},
        {"id": "_skip_walking",   "ws": 70, "we": 78, "_skip": True},
    ])

    # Act 1 clean contextual pickups (zero bleed on Catch!, brighter Pip p03_dark, warmer house, grounded Kit Sp4)
    pk_catch = slice_take_phrases("pickup_sp02_catch_t1", [
        {"id": "p02_outloud",     "ws": 0,  "we": 6,  "speaker": "narrator", "canon": "Some things we say out loud, like...", "cut_after_sec": 2.53},
        {"id": "p02_catch",       "ws": 7,  "we": 7,  "speaker": "pip",      "canon": "Catch!", "start_sec": 2.53, "cut_after_sec": 3.25},
        {"id": "_skip_tail",      "ws": 8,  "we": 13, "_skip": True},
    ])
    pk_dark_house = slice_take_phrases("pickup_sp03_dark_house_t2", [
        {"id": "_skip_w1",        "ws": 0,  "we": 4,  "_skip": True},
        {"id": "p03_dark",        "ws": 5,  "we": 7,  "speaker": "pip",      "canon": "It's getting dark."},
        {"id": "_skip_w2",        "ws": 8,  "we": 13, "_skip": True},
        {"id": "p03_a_house",     "ws": 14, "we": 17, "speaker": "narrator", "canon": "Ah, that's a house.", "keep_breath": True},
        {"id": "_skip_w3",        "ws": 18, "we": 21, "_skip": True},
    ])
    pk_kit4 = slice_take_phrases("pickup_sp04_kit_t2", [
        {"id": "p04_walking",     "ws": 0,  "we": 2,  "speaker": "narrator", "canon": "He's walking away."},
        {"id": "p04_wait",        "ws": 3,  "we": 3,  "speaker": "kit",      "canon": "Wait."},
        {"id": "p04_whysay",      "ws": 4,  "we": 8,  "speaker": "kit",      "canon": "Why did you say that?"},
        {"id": "_skip_w2",        "ws": 9,  "we": 12, "_skip": True},
    ])

    a2 = slice_take_phrases("act2_t2", [
        {"id": "_warmup2",        "ws": 0,  "we": 5,  "_skip": True},
        {"id": "p05_whyask",      "ws": 6,  "we": 9,  "speaker": "pip",      "canon": "Why do you ask?"},
        {"id": "p05_clarify",     "ws": 10, "we": 11, "speaker": "kit",      "canon": "To clarify."},
        {"id": "p05_whyclar",     "ws": 12, "we": 13, "speaker": "pip",      "canon": "Why clarify?"},
        {"id": "p05_assume",      "ws": 14, "we": 18, "speaker": "kit",      "canon": "I don't assume to know."},
        {"id": "p06_whatdont",    "ws": 19, "we": 22, "speaker": "pip",      "canon": "What don't you know?"},
        {"id": "p06_intend",      "ws": 23, "we": 25, "speaker": "kit",      "canon": "What you intend."},
        {"id": "p06_whatdo",      "ws": 26, "we": 29, "speaker": "pip",      "canon": "What do I intend?"},
        {"id": "p06_asking",      "ws": 30, "we": 33, "speaker": "kit",      "canon": "That's what I'm asking!", "keep_breath": True},
        {"id": "p07_help",        "ws": 34, "we": 36, "speaker": "kit",      "canon": "Help me clarify."},
        {"id": "p07_inside",      "ws": 37, "we": 46, "speaker": "kit",      "canon": "Did you intend to imply it's time to go inside?"},
        {"id": "p08_no",          "ws": 47, "we": 54, "speaker": "pip",      "canon": "No! We don't have to go in yet.", "cut_after_sec": 21.72},
        {"id": "p08_pop",         "ws": 55, "we": 55, "speaker": "narrator", "canon": "Pop!", "start_sec": 21.72, "cut_after_sec": 22.45},
        {"id": "p08_phew",        "ws": 56, "we": 56, "speaker": "kit",      "canon": "Phew!", "start_sec": 22.45, "keep_breath": True},
        {"id": "p08_wait",        "ws": 57, "we": 57, "speaker": "kit",      "canon": "...Wait."},
    ])

    a3 = slice_take_phrases("act3_t1", [
        {"id": "_warmup3",        "ws": 0,  "we": 8,  "_skip": True},
        {"id": "p09_flash",       "ws": 9,  "we": 17, "speaker": "kit",      "canon": "Did you intend to imply we need a flashlight?"},
        {"id": "p10_no",          "ws": 18, "we": 24, "speaker": "pip",      "canon": "No! I can still see it fine.", "cut_after_sec": 9.01},
        {"id": "p10_pop",         "ws": 25, "we": 25, "speaker": "narrator", "canon": "Pop!", "start_sec": 9.01, "cut_after_sec": 9.65},
        {"id": "p10_anything",    "ws": 26, "we": 34, "speaker": "kit",      "canon": "Wait... did you intend to imply anything at all?", "start_sec": 9.65, "keep_breath": True},
        {"id": "p11_no",          "ws": 35, "we": 40, "speaker": "pip",      "canon": "No! I didn't intend to imply.", "keep_breath": True},
        {"id": "p11_saw",         "ws": 41, "we": 46, "speaker": "pip",      "canon": "I just said what I saw."},
        {"id": "p11_ohlook",      "ws": 47, "we": 48, "speaker": "pip",      "canon": "Oh—look!", "keep_breath": True},
        {"id": "p12_fireflies",   "ws": 49, "we": 49, "speaker": "pip",      "canon": "Fireflies!"},
        {"id": "p12_good_in",     "ws": 50, "we": 55, "speaker": "pip",      "canon": "Good thing you didn't go inside."},
        {"id": "p12_good_ass",    "ws": 56, "we": 60, "speaker": "kit",      "canon": "Good thing I didn't assume."},
    ])

    a4 = slice_take_phrases("act4_t1", [
        {"id": "_warmup4",        "ws": 0,  "we": 10, "_skip": True},
        {"id": "p13_whyask",      "ws": 11, "we": 14, "speaker": "pip",      "canon": "Why do you ask?"},
        {"id": "p13_clarify",     "ws": 15, "we": 18, "speaker": "kit",      "canon": "I ask to clarify"},
        {"id": "p13_seed_rest",   "ws": 19, "we": 29, "speaker": "kit",      "canon": "because I don't assume to know if you intend to imply."},
        {"id": "p14_chilly",      "ws": 30, "we": 32, "speaker": "pip",      "canon": "Brrr... it's getting chilly.", "start_sec": 11.75, "keep_breath": True},
        {"id": "p15_just",        "ws": 33, "we": 35, "speaker": "kit",      "canon": "Just to clarify—"},
        {"id": "p15_inside",      "ws": 36, "we": 45, "speaker": "kit",      "canon": "Did you intend to imply it's time to go inside?"},
        {"id": "p15_yes",         "ws": 46, "we": 48, "speaker": "pip",      "canon": "This time? Yes!", "keep_breath": True},
        {"id": "p15_know",        "ws": 49, "we": 51, "speaker": "kit",      "canon": "Now I know."},
    ])

    clips: dict[str, dict] = {}
    for d in (a1, pk_catch, pk_dark_house, pk_kit4, a2, a3, a4):
        clips.update(d)

    # Calibrate per-speaker soundstage balance & bounded micro-leveling
    calibrate_and_level_clips(clips, target_anchor_db=-21.5)

    # =========================================================================
    # CRITIC-VERIFIED SCENE & PHRASE TIMELINE (Audio-First Master Clock!)
    # =========================================================================
    plan = [
        {
            "id": "s00_cover", "title": "Front Cover",
            "trans_in": {"type": "fade_in", "dur": 0.90},
            "pre": 4.20, "items": [], "post": 0.0,
        },
        {
            "id": "s01a_halftitle", "title": "Half-Title (Page 1)",
            "trans_in": {"type": "book_turn", "dur": 0.65, "sfx": "book_open"},
            "pre": 2.40, "items": [], "post": 0.0,
        },
        {
            "id": "s01b_title", "title": "Spread 1 — Dedication & Title",
            "trans_in": {"type": "book_turn", "dur": 0.60, "sfx": "page_turn_1"},
            "pre": 1.40,
            "items": [
                ("p01_title",      0.95),
                ("p01_author",     1.05),
                ("p01_dedication", 1.7853),
            ],
            "post": 0.0,
        },
        {
            "id": "s02_catch", "title": "Spread 2 — The Visual Rule",
            "trans_in": {"type": "book_turn", "dur": 0.60, "sfx": "page_turn_2"},
            "pre": 0.85,
            "items": [
                ("p02_outloud",  0.65),
                ("p02_catch",    1.65),
                ("p02_inside",   1.75),
                ("p02_likethis", 0.90),
                ("p02_badoink",  1.65),
            ],
            "post": 0.0,
        },
        {
            "id": "s03_dark", "title": "Spread 3 — The Spark",
            "trans_in": {"type": "dissolve", "dur": 0.55},
            "pre": 0.85,
            "items": [
                ("p03_dark",     1.75),
                ("p03_q_pip",    2.25),
                ("p03_a_sunset", 1.55),
                ("p03_q_kit",    2.30),
                ("p03_a_house",  1.75),
            ],
            "post": 0.0,
        },
        {
            "id": "s04_agency", "title": "Spread 4 — Agency Diptych",
            "trans_in": {"type": "dissolve", "dur": 0.55},
            "pre": 0.95,
            "items": [
                ("p04_his_house", 1.15),
                ("p04_q_doing",   2.20),
                ("p04_walking",   1.85),
                ("p04_wait",      0.75),
                ("p04_whysay",    1.45),
            ],
            "post": 0.0,
        },
        {
            "id": "s05_clarify", "title": "Spread 5 — Q&A Loop, Part 1",
            "trans_in": {"type": "dissolve", "dur": 0.50},
            "pre": 0.75,
            "items": [
                ("p05_whyask",  1.05),
                ("p05_clarify", 1.05),
                ("p05_whyclar", 1.05),
                ("p05_assume",  1.40),
            ],
            "post": 0.0,
        },
        {
            "id": "s06_loop", "title": "Spread 6 — Comedic Circle",
            "trans_in": {"type": "dissolve", "dur": 0.45},
            "pre": 0.65,
            "items": [
                ("p06_whatdont", 0.90),
                ("p06_intend",   0.90),
                ("p06_whatdo",   1.05),
                ("p06_asking",   1.60),
            ],
            "post": 0.0,
        },
        {
            "id": "s07_inside", "title": "Spread 7 — Pass 1: Going Inside",
            "trans_in": {"type": "dissolve", "dur": 0.50},
            "pre": 0.75,
            "items": [
                ("p07_help",   0.90),
                ("p07_inside", 1.45),
            ],
            "post": 0.0,
        },
        {
            "id": "s08_pop1", "title": "Spread 8 — Pass 1 Clears (POP!)",
            "trans_in": {"type": "dissolve", "dur": 0.45},
            "pre": 0.65,
            "items": [
                ("p08_no",   0.70),
                ("p08_pop",  0.90),
                ("p08_phew", 1.00),
                ("p08_wait", 1.25),
            ],
            "post": 0.0,
        },
        {
            "id": "s09_grass", "title": "Spread 9 — Low Grass & Flashlight",
            "trans_in": {"type": "dissolve", "dur": 0.55},
            "pre": 2.00,
            "items": [
                ("p09_flash", 2.05),
            ],
            "post": 0.0,
        },
        {
            "id": "s10a_scoop", "title": "Spread 10A — Pass 2 Clears (POP!)",
            "trans_in": {"type": "dissolve", "dur": 0.45},
            "pre": 0.60,
            "items": [
                ("p10_no",  0.70),
                ("p10_pop", 0.75),
            ],
            "post": 0.0,
        },
        {
            "id": "s10b_closeup", "title": "Spread 10B — Extreme Close-Up",
            "trans_in": {"type": "hard_cut", "dur": 0.0},
            "pre": 0.85,
            "items": [
                ("p10_anything", 1.80),
            ],
            "post": 0.0,
        },
        {
            "id": "s11_gate0", "title": "Spread 11 — Gate State 0 + First Firefly",
            "trans_in": {"type": "dissolve", "dur": 0.55},
            "pre": 0.70,
            "items": [
                ("p11_no",     0.50),
                ("p11_saw",    1.35),
                ("p11_ohlook", 1.55),
            ],
            "post": 0.0,
        },
        {
            "id": "s12_fireflies", "title": "Spread 12 — Firefly Wonder Climax",
            "trans_in": {"type": "twilight_dissolve", "dur": 0.62},
            "pre": 0.90,
            "items": [
                ("p12_fireflies", 1.85),
                ("p12_good_in",   1.75),
                ("p12_good_ass",  1.90),
            ],
            "post": 0.0,
        },
        {
            "id": "s13_seed", "title": "Spread 13 — Earned Five-Word Sentence",
            "trans_in": {"type": "dissolve", "dur": 0.65},
            "pre": 0.90,
            "items": [
                ("p13_whyask",    1.25),
                ("p13_clarify",   0.55),
                ("p13_seed_rest", 2.40),
            ],
            "post": 0.0,
        },
        {
            "id": "s14_chilly", "title": "Spread 14 — Chilly Breeze & Wordless Grin",
            "trans_in": {"type": "dissolve", "dur": 0.65},
            "pre": 1.35,
            "items": [
                ("p14_chilly", 3.45),
            ],
            "post": 0.0,
        },
        {
            "id": "s15_home", "title": "Spread 15 — Boolean Flip & Walking Home",
            "trans_in": {"type": "dissolve", "dur": 0.55},
            "pre": 0.75,
            "items": [
                ("p15_just",   0.78),
                ("p15_inside", 1.35),
                ("p15_yes",    1.55),
                ("p15_know",   2.75),
            ],
            "post": 0.0,
        },
        {
            "id": "s16a_colophon", "title": "Page 32 — Quiet Colophon",
            "trans_in": {"type": "book_turn", "dur": 0.65, "sfx": "page_turn_3"},
            "pre": 4.20, "items": [], "post": 0.0,
        },
        {
            "id": "s16b_backcover", "title": "Back Cover — Five-Word Constellation",
            "trans_in": {"type": "twilight_dissolve", "dur": 0.65},
            "pre": 7.40, "items": [], "post": 0.0,
        },
    ]

    cursor = 0.0
    scenes_out = []
    phrases_out = {}
    captions = []
    placements = []

    for sc in plan:
        sc_start = cursor
        cursor += sc["pre"]
        sc_phrases = []
        for pid, pause_after in sc["items"]:
            c = clips[pid]
            clip_start = max(sc_start + 0.05, cursor - c["word_offset"])
            spoken_start = clip_start + c["word_offset"]
            spoken_end = spoken_start + c["speech_dur"]
            clip_end = clip_start + c["dur"]

            abs_words = [
                {
                    "word": w["word"],
                    "start": round(clip_start + w["start"], 4),
                    "end": round(clip_start + w["end"], 4),
                }
                for w in c["rel_words"]
            ]
            first_word_t = abs_words[0]["start"] if abs_words else spoken_start
            vis_start = min(spoken_end - 0.08, max(spoken_start, first_word_t))
            p_entry = {
                "id": pid,
                "scene": sc["id"],
                "speaker": c["speaker"],
                "take": c["take"],
                "canon": c["canon"],
                "clip_start": round(clip_start, 4),
                "clip_end": round(clip_end, 4),
                "start": round(spoken_start, 4),
                "vis_start": round(vis_start, 4),
                "end": round(spoken_end, 4),
                "words": abs_words,
            }
            phrases_out[pid] = p_entry
            sc_phrases.append(pid)
            placements.append((clip_start, c["clip"], c["speaker"], pid))
            captions.append({
                "id": pid,
                "start": round(spoken_start, 3),
                "end": round(max(spoken_end + 0.30, spoken_start + 0.85), 3),
                "text": c["canon"],
            })
            cursor = spoken_end + pause_after
        cursor += sc["post"]
        scenes_out.append({
            "id": sc["id"],
            "title": sc["title"],
            "start": round(sc_start, 4),
            "end": round(cursor, 4),
            "dur": round(cursor - sc_start, 4),
            "trans_in": sc["trans_in"],
            "phrases": sc_phrases,
        })

    total_frames = int(math.ceil(cursor * FPS))
    total_dur = total_frames / float(FPS)
    scenes_out[-1]["end"] = round(total_dur, 4)
    scenes_out[-1]["dur"] = round(total_dur - scenes_out[-1]["start"], 4)

    for i in range(len(captions) - 1):
        captions[i]["end"] = min(captions[i]["end"], round(captions[i + 1]["start"] - 0.04, 3))

    n_samples = int(round(total_dur * SR))
    voice = np.zeros(n_samples, dtype=np.float64)
    stems = {spk: np.zeros(n_samples, dtype=np.float64) for spk in ("narrator", "pip", "kit")}
    for clip_start, seg, spk, pid in placements:
        i0 = int(round(clip_start * SR))
        i1 = min(n_samples, i0 + len(seg))
        voice[i0:i1] += seg[:i1 - i0]
        stems[spk][i0:i1] += seg[:i1 - i0]

    voice_wav = os.path.join(AUDIO_DIR, "voice_assembled.wav")
    voice_mp3 = os.path.join(AUDIO_DIR, "voice_assembled.mp3")
    wavfile.write(voice_wav, SR, np.clip(voice, -0.999, 0.999).astype(np.float32))
    for spk, arr in stems.items():
        wavfile.write(os.path.join(AUDIO_DIR, f"voice_{spk}.wav"), SR, np.clip(arr, -0.999, 0.999).astype(np.float32))
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", voice_wav, "-c:a", "libmp3lame", "-b:a", "192k", voice_mp3],
        check=True,
    )

    s_by_id = {s["id"]: s for s in scenes_out}
    music_map = {
        "key": "D major",
        "bpm": 72,
        "cue_a": {
            "start": 0.0,
            "act2_start": round(s_by_id["s05_clarify"]["start"], 3),
            "end": round(s_by_id["s10b_closeup"]["start"] - 0.35, 3),
            "dur": round(s_by_id["s10b_closeup"]["start"] - 0.35, 3),
        },
        "cue_b": {
            "start": round(phrases_out["p11_ohlook"]["start"] - 0.45, 3),
            "end": round(s_by_id["s14_chilly"]["start"] + 0.15, 3),
            "dur": round((s_by_id["s14_chilly"]["start"] + 0.15) - (phrases_out["p11_ohlook"]["start"] - 0.45), 3),
        },
        "cue_c": {
            "start": round(s_by_id["s15_home"]["start"] - 0.15, 3),
            "end": round(total_dur, 3),
            "dur": round(total_dur - (s_by_id["s15_home"]["start"] - 0.15), 3),
        },
    }

    badoink_w = phrases_out["p02_badoink"]["words"]
    seed_w = phrases_out["p13_clarify"]["words"] + phrases_out["p13_seed_rest"]["words"]
    core_word_times = {}
    for cw in ("clarify", "assume", "know", "intend", "imply"):
        for w in seed_w:
            if cw in w["word"].lower():
                core_word_times[cw] = {"start": w["start"], "end": w["end"]}
                break

    yes_words = phrases_out["p15_yes"]["words"]
    yes_word_t = yes_words[-1]["start"] if yes_words else (phrases_out["p15_yes"]["vis_start"] + 0.95)
    # 3 distinct b'doink beats from Whisper (A/twink pairs at idx 0, 2, 4)
    hero_cues = {
        "badoink_beats": [
            round(badoink_w[0]["start"], 4),
            round(badoink_w[2]["start"], 4) if len(badoink_w) >= 3 else round(badoink_w[0]["start"] + 0.90, 4),
            round(badoink_w[4]["start"], 4) if len(badoink_w) >= 5 else round(badoink_w[0]["start"] + 1.80, 4),
        ],
        "sp04_right_reveal": round(phrases_out["p04_wait"]["vis_start"] - 0.55, 4),
        "sp08_pop_sfx": round(phrases_out["p08_pop"]["vis_start"] - 0.025, 4),
        "sp10_pop_sfx": round(phrases_out["p10_pop"]["vis_start"] - 0.025, 4),
        "sp11_firefly_spark": round(phrases_out["p11_ohlook"]["vis_start"] - 0.08, 4),
        "sp13_core_words": core_word_times,
        "sp14_breeze_start": round(phrases_out["p14_chilly"]["vis_start"] - 0.45, 4),
        "sp14_kit_blink": round(phrases_out["p14_chilly"]["end"] + 1.75, 4),
        "sp15_cloud_merge": round(yes_word_t - 0.52, 4),
    }

    takes_locked = {}
    for k, tname in [
        ("act1", "act1_t1"),
        ("act2", "act2_t2"),
        ("act3", "act3_t1"),
        ("act4", "act4_t1"),
        ("pickup_sp02_catch", "pickup_sp02_catch_t1"),
        ("pickup_sp03_dark_house", "pickup_sp03_dark_house_t2"),
        ("pickup_sp04_kit", "pickup_sp04_kit_t2"),
    ]:
        _, _, meta = load_take(tname)
        takes_locked[k] = f"{tname} ({meta.get('request_id', '')})"

    timing = {
        "fps": FPS,
        "sample_rate": SR,
        "frames": total_frames,
        "duration": round(total_dur, 4),
        "recorded_word_speed_changed": False,
        "cast": {
            "narrator": "Roger - Calm, Clear and Neutral (1L0ubPimgT4w6tFx3EmH)",
            "pip":      "Emma - Adorable and Upbeat (pPdl9cQBQq4p6mRkZy2Z)",
            "kit":      "Teddy Twinkle - Cute Cartoon (XjGYkUkzth8BPs29fmcV)",
        },
        "takes_locked": takes_locked,
        "scenes": scenes_out,
        "phrases": phrases_out,
        "music": music_map,
        "hero_cues": hero_cues,
        "captions": captions,
    }
    timing_path = os.path.join(AUDIO_DIR, "timing.json")
    with open(timing_path, "w") as f:
        json.dump(timing, f, indent=2)

    srt_lines = []
    vtt_lines = ["WEBVTT\n"]
    for idx, cap in enumerate(captions, 1):
        srt_lines.append(f"{idx}\n{format_srt_ts(cap['start'])} --> {format_srt_ts(cap['end'])}\n{cap['text']}\n")
        vtt_lines.append(f"{format_vtt_ts(cap['start'])} --> {format_vtt_ts(cap['end'])}\n{cap['text']}\n")
    with open(os.path.join(AUDIO_DIR, "film.srt"), "w") as f:
        f.write("\n".join(srt_lines))
    with open(os.path.join(AUDIO_DIR, "film.vtt"), "w") as f:
        f.write("\n".join(vtt_lines))

    print(f"\n=== MASTER CLOCK LOCKED: {total_dur:.2f}s ({total_dur/60:.2f} min, {total_frames} frames @ {FPS} fps) ===")
    for s in scenes_out:
        print(f"  {s['id']:16s}  {s['start']:6.2f} -> {s['end']:6.2f} ({s['dur']:5.2f}s)  [{s['trans_in']['type']:17s}]  {s['title']}")
    print("\n=== MUSIC CUE WINDOWS (D major, 72 BPM) ===")
    print(json.dumps(music_map, indent=2))
    print("\n=== HERO ANIMATION CUES ===")
    print(json.dumps(hero_cues, indent=2))


if __name__ == "__main__":
    main()
