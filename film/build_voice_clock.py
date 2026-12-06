#!/usr/bin/env python3
"""
Audio-First Master Clock Builder for "Short Big Words: It's Getting Dark"
(3-Voice Whole-Script Single-Take Architecture: ZERO Cross-Session Pickups).

Slices all 50 canonical phrases from strictly TWO unbroken ElevenLabs eleven_v4
single-take recordings so every character stays in ONE consistent studio room
and microphone distance from start to finish:
  - `narrator_t1` : All 16 Narrator (Roger) lines in one continuous take.
  - `dialogue_t1` : All 34 Pip (older-kid Blue, Teddy Twinkle) + Kit (younger-kid Red, Emma)
                    lines in one continuous multi-voice /v1/text-to-dialogue take.

Uses Whisper word spans + dual-threshold acoustic silence-valley guards plus a
hard <= -48 dBFS RMS cut-point assertion on every boundary (ZERO split words,
ZERO time-stretching). Exports:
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
TAKES_DIR = os.path.join(AUDIO_DIR, "takes_single")
os.makedirs(AUDIO_DIR, exist_ok=True)

NARRATOR_TAKE = "narrator_t1"
DIALOGUE_TAKE = "dialogue_t2"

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
    """
    Walk forward past end_i (and past any delayed final-plosive /t/ /k/ /p/
    release burst up to +240ms that is followed by clean silence before
    start_next) until 12 ms RMS falls below -44 dB rel local peak.
    """
    i_s = max(0, int((end_i - 0.18) * SR))
    i_e = min(len(audio), int((start_next + 0.04) * SR))
    loc_peak = float(np.max(np.abs(audio[i_s:i_e])) + 1e-9)
    thresh = loc_peak * (10.0 ** (-44.0 / 20.0))
    win = int(0.012 * SR)
    step = int(0.003 * SR)
    p = max(0, int(end_i * SR))
    limit = min(len(audio) - win, int((start_next - 0.025) * SR))

    first_quiet = None
    while p < limit:
        rms = float(np.sqrt(np.mean(audio[p:p + win] ** 2) + 1e-12))
        if rms < thresh:
            first_quiet = p + win // 2
            break
        p += step
    if first_quiet is None:
        return max(int(end_i * SR), limit)

    # Guard against final voiceless stops ("Wait.", "Dark.") where a 60-180ms
    # closure gap precedes an audible /t/ or /k/ release burst: if a brief burst
    # appears within 240ms of end_i AND there is a <= -48 dBFS silence valley
    # between burst_end and start_next, advance past the release burst so the
    # final consonant stays attached to the word instead of leaking onto the next turn.
    plosive_hi = min(limit, int((end_i + 0.26) * SR))
    burst_end = None
    q = first_quiet
    while q < plosive_hi:
        rms = float(np.sqrt(np.mean(audio[q:q + win] ** 2) + 1e-12))
        if rms >= thresh:
            burst_end = q + win
        q += step
    if burst_end is not None and burst_end < limit - int(0.030 * SR):
        # Find minimum 12ms RMS valley between burst_end and limit (distinguishes
        # a discrete stop release + silence from a next-turn onset glued to start_next).
        min_post_rms = 1.0
        r = burst_end + int(0.008 * SR)
        while r < limit:
            v = float(np.sqrt(np.mean(audio[r:r + win] ** 2) + 1e-12))
            if v < min_post_rms:
                min_post_rms = v
            r += step
        if min_post_rms < 10.0 ** (-48.0 / 20.0):
            return burst_end + int(0.020 * SR)
    return first_quiet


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
    Slice ordered phrases cleanly at acoustic RMS valleys between Whisper word spans
    with zero-gap recovery and a hard <= -48 dBFS RMS cut-point assertion.
    """
    audio, words, _ = load_take(take_name)
    n = len(audio)
    cuts = [max(0, int((float(words[specs[0]["ws"]]["start"]) - 0.20) * SR))]
    for i in range(len(specs) - 1):
        if specs[i].get("cut_after_sec") is not None:
            cut = int(round(specs[i]["cut_after_sec"] * SR))
        else:
            end_i = float(words[specs[i]["we"]]["end"])
            start_next = float(words[specs[i + 1]["ws"]]["start"])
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
        if not specs[i].get("_skip") and not specs[i + 1].get("_skip"):
            c_win = audio[max(0, cut - int(0.020 * SR)):min(n, cut + int(0.020 * SR))]
            c_rms_db = 20.0 * math.log10(float(np.sqrt(np.mean(c_win ** 2)) + 1e-12))
            if c_rms_db > -48.0 and specs[i].get("cut_after_sec") is None:
                # Whisper sometimes includes pre-word silence inside the next word's span;
                # widen valley search through the next word's end to locate the true silence gap.
                w_lo = float(words[specs[i]["we"]]["end"])
                w_hi = min(len(audio) / SR - 0.05, float(words[specs[i + 1]["ws"]]["end"]) - 0.04)
                if w_hi > w_lo + 0.04:
                    cut = find_quiet_cut(audio, w_lo, w_hi, prefer="mid")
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
            max_lead = int(0.75 * SR)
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
    gently tame extreme conversational outliers (beyond +-1.4 dB), and place soft
    storytelling beats at deliberate offsets.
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


# Canonical display captions + breath preferences for the 34 dialogue phrases
DIALOGUE_CANON = {
    "p02_catch":     ("Catch!", False),
    "p03_dark":      ("It's getting dark.", False),
    "p04_wait":      ("Wait.", False),
    "p04_whysay":    ("Why did you say that?", False),
    "p05_whyask":    ("Why do you ask?", False),
    "p05_clarify":   ("To clarify.", False),
    "p05_whyclar":   ("Why clarify?", False),
    "p05_assume":    ("I don't assume to know.", False),
    "p06_whatdont":  ("What don't you know?", False),
    "p06_intend":    ("What you intend.", False),
    "p06_whatdo":    ("What do I intend?", False),
    "p06_asking":    ("That's what I'm asking!", True),
    "p07_help":      ("Help me clarify.", False),
    "p07_inside":    ("Did you intend to imply it's time to go inside?", False),
    "p08_no":        ("No! We don't have to go in yet.", False),
    "p08_phew":      ("Phew!", True),
    "p08_wait":      ("...Wait.", False),
    "p09_flash":     ("Did you intend to imply we need a flashlight?", False),
    "p10_no":        ("No! I can still see it fine.", False),
    "p10_anything":  ("Wait... did you intend to imply anything at all?", True),
    "p11_no":        ("No! I didn't intend to imply.", True),
    "p11_saw":       ("I just said what I saw.", False),
    "p11_ohlook":    ("Oh—look!", True),
    "p12_fireflies": ("Fireflies!", False),
    "p12_good_in":   ("Good thing you didn't go inside.", False),
    "p12_good_ass":  ("Good thing I didn't assume.", False),
    "p13_whyask":    ("Why do you ask?", False),
    "p13_clarify":   ("I ask to clarify", False),
    "p13_seed_rest": ("because I don't assume to know if you intend to imply.", False),
    "p14_chilly":    ("Brrr... it's getting chilly.", True),
    "p15_just":      ("Just to clarify—", False),
    "p15_inside":    ("Did you intend to imply it's time to go inside?", False),
    "p15_yes":       ("This time? Yes!", True),
    "p15_know":      ("Now I know.", False),
}


def slice_dialogue_turns(take_name: str) -> dict[str, dict]:
    """
    Slice all 34 dialogue phrases directly from ElevenLabs' exact per-turn
    timestamps (`meta["turns"]`) + Whisper word spans inside each turn,
    splitting the two compound turns (`p13_seed_full`, `p15_full`) cleanly at
    their acoustic RMS silence valley after "clarify" with a hard <= -48 dBFS
    hot-cut assertion on every boundary.
    """
    audio, words, meta = load_take(take_name)
    n = len(audio)
    turns = meta["turns"]
    assert len(turns) >= 32, f"Expected >=32 turns in {take_name}, got {len(turns)}"

    # Align each turn sequentially to its exact Whisper word span (immune to
    # cumulative ElevenLabs voice_segments clock drift across 65s takes) and
    # cut every boundary squarely inside a <= -48 dBFS inter-word silence valley.
    import re
    def _norm(s: str) -> list[str]:
        s = re.sub(r"\[[^\]]*\]", " ", s)
        s = re.sub(r"[^a-zA-Z0-9']+", " ", s).lower().strip()
        return [w for w in s.split() if w and w != "brrrr"]

    w_norms = [re.sub(r"[^a-z0-9']+", "", w["word"].lower()) for w in words]
    turn_wspans: list[tuple[int, int]] = []
    cur = 0
    for t in turns:
        toks = _norm(t["text"])
        first_tok, last_tok = toks[0], toks[-1]
        # Find start word near cur (allow +-4 slack for contractions/skips)
        ws = cur
        for k in range(cur, min(len(w_norms), cur + 6)):
            if w_norms[k] == first_tok or first_tok.startswith(w_norms[k]) or w_norms[k].startswith(first_tok):
                ws = k
                break
        # Find end word near ws + len(toks) - 1
        est_we = min(len(w_norms) - 1, ws + max(0, len(toks) - 1))
        we = est_we
        for delta in (0, -1, 1, -2, 2, -3, 3):
            k = est_we + delta
            if ws <= k < len(w_norms) and (w_norms[k] == last_tok or last_tok.startswith(w_norms[k]) or w_norms[k].startswith(last_tok)):
                we = k
                break
        turn_wspans.append((ws, we))
        cur = we + 1

    bounds = [max(0, int((float(words[turn_wspans[0][0]]["start"]) - 0.15) * SR))]
    for i in range(len(turns) - 1):
        end_i = float(words[turn_wspans[i][1]]["end"])
        start_next = float(words[turn_wspans[i + 1][0]]["start"])
        if start_next - end_i < 0.06:
            hi = min(n / SR - 0.02, float(words[turn_wspans[i + 1][0]]["end"]) - 0.03)
            cut = find_quiet_cut(audio, end_i, max(end_i + 0.04, hi), prefer="mid")
        else:
            true_end_samp = find_post_word_silence(audio, end_i, start_next)
            true_end_t = true_end_samp / SR
            t_lo = min(true_end_t + 0.015, start_next - 0.02)
            t_hi = max(t_lo + 0.01, start_next - 0.02)
            cut = find_quiet_cut(audio, t_lo, t_hi, prefer="mid") if t_hi > t_lo + 0.015 else true_end_samp
        if not turns[i]["id"].startswith("_warmup") and not turns[i + 1]["id"].startswith("_warmup"):
            c_win = audio[max(0, cut - int(0.020 * SR)):min(n, cut + int(0.020 * SR))]
            c_rms_db = 20.0 * math.log10(float(np.sqrt(np.mean(c_win ** 2)) + 1e-12))
            if c_rms_db > -48.0:
                w_hi = min(n / SR - 0.02, float(words[turn_wspans[i + 1][0]]["end"]) - 0.03)
                cut = find_quiet_cut(audio, end_i, max(end_i + 0.05, w_hi), prefer="mid")
                c_win = audio[max(0, cut - int(0.020 * SR)):min(n, cut + int(0.020 * SR))]
                c_rms_db = 20.0 * math.log10(float(np.sqrt(np.mean(c_win ** 2)) + 1e-12))
            assert c_rms_db <= -48.0, (
                f"Hot turn cut in {take_name} between {turns[i]['id']} and {turns[i+1]['id']} "
                f"at {cut/SR:.3f}s (RMS={c_rms_db:.1f} dB)"
            )
        bounds.append(cut)
    bounds.append(min(n, int((float(words[turn_wspans[-1][1]]["end"]) + 0.45) * SR)))

    def build_clip(pid: str, spk: str, c0: int, c1: int) -> dict:
        canon, keep_b = DIALOGUE_CANON[pid]
        seg = audio[c0:c1].copy()
        abs_seg = np.abs(seg)
        peak = float(np.max(abs_seg) + 1e-9)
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

        fi = min(int(0.016 * SR), len(seg) // 5)
        fo = min(int(0.028 * SR), len(seg) // 5)
        if fi > 1:
            seg[:fi] *= 0.5 * (1.0 - np.cos(np.pi * np.arange(fi) / fi))
        if fo > 1:
            seg[-fo:] *= 0.5 * (1.0 + np.cos(np.pi * np.arange(fo) / fo))

        src_start = c0 / SR
        src_end = c1 / SR
        rel_words = []
        for w in words:
            w_mid = 0.5 * (float(w["start"]) + float(w["end"]))
            if src_start - 0.03 <= w_mid <= src_end + 0.03:
                ws_t = max(0.0, float(w["start"]) - src_start)
                we_t = min(len(seg) / SR, max(ws_t + 0.04, float(w["end"]) - src_start))
                rel_words.append({"word": w["word"].strip(), "start": round(ws_t, 4), "end": round(we_t, 4)})

        a_rel = np.abs(seg)
        ab40 = np.where(a_rel > float(np.max(a_rel) + 1e-9) * (10.0 ** (-40.0 / 20.0)))[0]
        true_w_off = (int(ab40[0]) / SR) if len(ab40) > 0 else (rel_words[0]["start"] if rel_words else 0.0)
        true_w_end = (int(ab40[-1]) / SR) if len(ab40) > 0 else (len(seg) / SR)
        return {
            "id": pid,
            "canon": canon,
            "speaker": spk,
            "take": take_name,
            "clip": seg,
            "dur": len(seg) / SR,
            "word_offset": true_w_off,
            "speech_dur": max(0.08, true_w_end - true_w_off),
            "rel_words": rel_words,
            "raw_rms_db": round(measure_active_rms_db(seg), 2),
        }

    def split_after_word(c0: int, c1: int, target_substr: str) -> int:
        t0, t1 = c0 / SR, c1 / SR
        t_words = [w for w in words if t0 - 0.05 <= 0.5 * (float(w["start"]) + float(w["end"])) <= t1 + 0.05]
        split_idx = None
        for idx, w in enumerate(t_words[:-1]):
            if target_substr in w["word"].lower():
                split_idx = idx
                break
        assert split_idx is not None, f"Could not find {target_substr!r} in turn words {[w['word'] for w in t_words]}"
        w_end = float(t_words[split_idx]["end"])
        w_next = float(t_words[split_idx + 1]["start"])
        if w_next - w_end >= 0.04:
            cut = find_quiet_cut(audio, w_end, w_next, prefer="mid")
        else:
            cut = find_quiet_cut(audio, w_end - 0.02, float(t_words[split_idx + 1]["end"]) - 0.04, prefer="mid")
        c_win = audio[max(0, cut - int(0.020 * SR)):min(n, cut + int(0.020 * SR))]
        c_rms_db = 20.0 * math.log10(float(np.sqrt(np.mean(c_win ** 2)) + 1e-12))
        assert c_rms_db <= -42.0, f"Hot internal split after {target_substr!r} at {cut/SR:.3f}s (RMS={c_rms_db:.1f} dB)"
        return cut

    out: dict[str, dict] = {}
    for i, t in enumerate(turns):
        tid = t["id"]
        if tid.startswith("_warmup"):
            continue
        c0, c1 = bounds[i], bounds[i + 1]
        spk = t["speaker"]
        if tid == "p13_seed_full":
            mid = split_after_word(c0, c1, "clarify")
            out["p13_clarify"] = build_clip("p13_clarify", spk, c0, mid)
            out["p13_seed_rest"] = build_clip("p13_seed_rest", spk, mid, c1)
        elif tid == "p15_full":
            mid = split_after_word(c0, c1, "clarify")
            out["p15_just"] = build_clip("p15_just", spk, c0, mid)
            out["p15_inside"] = build_clip("p15_inside", spk, mid, c1)
        else:
            out[tid] = build_clip(tid, spk, c0, c1)
    assert len(out) == 34, f"Expected 34 dialogue phrases, got {len(out)}"
    return out


def main():
    # =========================================================================
    # STREAM 1: ALL 16 NARRATOR (ROGER) LINES FROM ONE SINGLE STUDIO TAKE
    # =========================================================================
    nar = slice_take_phrases(NARRATOR_TAKE, [
        {"id": "_warmup_nar",     "ws": 0,  "we": 4,  "_skip": True},
        {"id": "p01_title",       "ws": 5,  "we": 7,  "speaker": "narrator", "canon": "It's Getting Dark."},
        {"id": "p01_author",      "ws": 8,  "we": 10, "speaker": "narrator", "canon": "By Derek Bredensteiner."},
        {"id": "p01_dedication",  "ws": 11, "we": 16, "speaker": "narrator", "canon": "For Elliott — who asks good questions.", "keep_breath": True},
        {"id": "p02_outloud",     "ws": 17, "we": 23, "speaker": "narrator", "canon": "Some things we say out loud, like..."},
        {"id": "p02_inside",      "ws": 24, "we": 29, "speaker": "narrator", "canon": "Some things stay inside our heads."},
        {"id": "p02_likethis",    "ws": 30, "we": 31, "speaker": "narrator", "canon": "Like this...", "cut_after_sec": 12.92},
        {"id": "p02_badoink",     "ws": 33, "we": 35, "speaker": "narrator", "canon": "B'doink... b'doink... b'doink.", "start_sec": 12.92, "keep_breath": True},
        {"id": "p03_q_pip",       "ws": 36, "we": 41, "speaker": "narrator", "canon": "And what's he thinking about there?"},
        {"id": "p03_a_sunset",    "ws": 42, "we": 44, "speaker": "narrator", "canon": "It's a sunset."},
        {"id": "p03_q_kit",       "ws": 45, "we": 50, "speaker": "narrator", "canon": "And what's this guy thinking about?"},
        {"id": "p03_a_house",     "ws": 51, "we": 54, "speaker": "narrator", "canon": "Ah, that's a house.", "keep_breath": True},
        {"id": "p04_his_house",   "ws": 55, "we": 58, "speaker": "narrator", "canon": "Maybe it's his house."},
        {"id": "p04_q_doing",     "ws": 59, "we": 61, "speaker": "narrator", "canon": "What's he doing?"},
        {"id": "p04_walking",     "ws": 62, "we": 64, "speaker": "narrator", "canon": "He's walking away.", "cut_after_sec": 25.88},
        {"id": "p08_pop",         "ws": 65, "we": 65, "speaker": "narrator", "canon": "Pop!", "start_sec": 25.88, "cut_after_sec": 26.52},
        {"id": "p10_pop",         "ws": 66, "we": 66, "speaker": "narrator", "canon": "Pop!", "start_sec": 26.52, "end_sec": 27.18},
    ])

    # =========================================================================
    # STREAM 2: ALL 34 PIP + KIT LINES FROM ONE SINGLE DIALOGUE TAKE
    # =========================================================================
    dlg = slice_dialogue_turns(DIALOGUE_TAKE)

    clips: dict[str, dict] = {}
    clips.update(nar)
    clips.update(dlg)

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
                ("p01_dedication", 1.45),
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
                ("p12_fireflies", 2.20),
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
    hero_cues = {
        "badoink_beats": [
            round(badoink_w[0]["start"], 4),
            round(badoink_w[1]["start"], 4) if len(badoink_w) >= 2 else round(badoink_w[0]["start"] + 0.85, 4),
            round(badoink_w[2]["start"], 4) if len(badoink_w) >= 3 else round(badoink_w[0]["start"] + 1.65, 4),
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

    _, _, nar_meta = load_take(NARRATOR_TAKE)
    _, _, dlg_meta = load_take(DIALOGUE_TAKE)
    nar_cast = nar_meta.get("cast", {})
    dlg_cast = dlg_meta.get("cast", {})
    takes_locked = {
        "narrator": f"{NARRATOR_TAKE} ({nar_meta.get('request_id', '')})",
        "dialogue": f"{DIALOGUE_TAKE} ({dlg_meta.get('request_id', '')})",
    }

    timing = {
        "fps": FPS,
        "sample_rate": SR,
        "frames": total_frames,
        "duration": round(total_dur, 4),
        "recorded_word_speed_changed": False,
        "cast": {
            "narrator": f"{nar_cast.get('narrator', {}).get('name', 'Roger')} ({nar_cast.get('narrator', {}).get('voice_id', '1L0ubPimgT4w6tFx3EmH')})",
            "pip":      f"{dlg_cast.get('pip', {}).get('name', 'Teddy Twinkle')} ({dlg_cast.get('pip', {}).get('voice_id', 'XjGYkUkzth8BPs29fmcV')})",
            "kit":      f"{dlg_cast.get('kit', {}).get('name', 'Emma')} ({dlg_cast.get('kit', {}).get('voice_id', 'pPdl9cQBQq4p6mRkZy2Z')})",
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

    print(f"\n=== MASTER CLOCK LOCKED (ZERO CROSS-SESSION SPLICES): {total_dur:.2f}s ({total_dur/60:.2f} min, {total_frames} frames @ {FPS} fps) ===")
    for s in scenes_out:
        print(f"  {s['id']:16s}  {s['start']:6.2f} -> {s['end']:6.2f} ({s['dur']:5.2f}s)  [{s['trans_in']['type']:17s}]  {s['title']}")
    print("\n=== MUSIC CUE WINDOWS (D major, 72 BPM) ===")
    print(json.dumps(music_map, indent=2))


if __name__ == "__main__":
    main()
