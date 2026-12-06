#!/usr/bin/env python3
"""
Character Voice Consistency & Multi-Speaker Audit Suite for
"Short Big Words: It's Getting Dark".

Evaluates every phrase across all 3 cast voices (narrator / pip / kit) via:
  1. Per-character back-to-back ear reels (reel_narrator.mp3, reel_pip.mp3, reel_kit.mp3)
     plus act-seam transition clips for direct multimodal ear verification.
  2. Automated acoustic fingerprinting per phrase:
       - Active speech RMS (dBFS) & peak (dBFS)
       - Voiced F0 pitch median & IQR (Hz)
       - Voiced spectral centroid (Hz, brightness vs breathiness)
       - Turn-to-turn loudness deltas within scenes
  3. Speaker-identity embedding cosine similarity (voiced-frame MFCC + spectral
     envelope embeddings) verifying BOTH intra-character consistency AND
     positive inter-character separation (zero voice bleed between Pip/Kit/Roger).

Usage:
  python film/audit_voice_consistency.py --mode takes   # Score all raw act*_t* takes
  python film/audit_voice_consistency.py --mode assembled  # Audit assembled voice stem + timing.json
"""
import argparse
import json
import math
import os
import subprocess
import numpy as np
from scipy.fft import dct, rfft, rfftfreq
from scipy.io import wavfile
from scipy.signal import butter, filtfilt

SR = 48000
ROOT = os.path.dirname(os.path.abspath(__file__))
AUDIO_DIR = os.path.join(ROOT, "out", "audio")
TAKES_DIR = os.path.join(AUDIO_DIR, "takes_single")
AUDIT_DIR = os.path.join(AUDIO_DIR, "audit")
os.makedirs(AUDIT_DIR, exist_ok=True)

# Deliberately hushed/SFX/whispered phrases allowed to sit softer than normal dialogue
EXPRESSIVE_SOFT_IDS = {"p02_badoink", "p08_pop", "p10_pop", "p08_phew", "p11_ohlook", "p14_chilly"}

# Expected F0 tracking bands per character (Narrator < older-kid Pip < younger-kid Kit)
F0_BANDS = {
    "narrator": (75.0, 220.0),
    "pip":      (135.0, 380.0),
    "kit":      (170.0, 440.0),
}


def read_mono_f64(path: str) -> tuple[int, np.ndarray]:
    sr, d = wavfile.read(path)
    d = d.astype(np.float64)
    if np.max(np.abs(d)) > 2.0:
        d /= 32768.0
    if d.ndim == 2:
        d = d.mean(axis=1)
    return sr, d


def hz_to_mel(hz: np.ndarray) -> np.ndarray:
    return 2595.0 * np.log10(1.0 + hz / 700.0)


def mel_to_hz(mel: np.ndarray) -> np.ndarray:
    return 700.0 * (10.0 ** (mel / 2595.0) - 1.0)


def build_mel_filterbank(sr: int, n_fft: int, n_mels: int = 32, fmin: float = 80.0, fmax: float = 7800.0) -> np.ndarray:
    freqs = rfftfreq(n_fft, 1.0 / sr)
    mels = np.linspace(hz_to_mel(np.array([fmin]))[0], hz_to_mel(np.array([fmax]))[0], n_mels + 2)
    hz_pts = mel_to_hz(mels)
    fb = np.zeros((n_mels, len(freqs)), dtype=np.float64)
    for m in range(n_mels):
        f_l, f_c, f_r = hz_pts[m], hz_pts[m + 1], hz_pts[m + 2]
        up = (freqs - f_l) / max(1e-9, f_c - f_l)
        dn = (f_r - freqs) / max(1e-9, f_r - f_c)
        fb[m] = np.maximum(0.0, np.minimum(up, dn))
    return fb


_MEL_FB = build_mel_filterbank(SR, 2048, n_mels=32)


def analyze_clip(seg: np.ndarray, sr: int, speaker: str) -> dict:
    """Compute acoustic metrics and a speaker-identity embedding vector for one phrase."""
    if len(seg) < int(0.05 * sr):
        return {
            "dur": round(len(seg) / sr, 3),
            "active_rms_db": -99.0,
            "peak_db": -99.0,
            "f0_med": 0.0,
            "f0_iqr": 0.0,
            "centroid_hz": 0.0,
            "embedding": None,
        }

    peak = float(np.max(np.abs(seg)) + 1e-12)
    peak_db = 20.0 * math.log10(peak)

    # Frame-level analysis (42.7ms window, 10ms hop)
    n_fft = 2048
    hop = int(0.010 * sr)
    win = np.hanning(n_fft)
    n_frames = max(1, (len(seg) - n_fft) // hop + 1)
    if len(seg) < n_fft:
        seg_pad = np.pad(seg, (0, n_fft - len(seg)))
    else:
        seg_pad = seg

    frame_rms = []
    frame_f0 = []
    frame_cent = []
    frame_mfcc = []
    freqs = rfftfreq(n_fft, 1.0 / sr)
    f0_lo, f0_hi = F0_BANDS.get(speaker, (80.0, 420.0))
    lag_lo = int(sr / f0_hi)
    lag_hi = int(sr / f0_lo)

    # Global active threshold: frames within 28 dB of clip peak RMS (and > -48 dBFS)
    raw_rms = []
    for k in range(n_frames):
        fr = seg_pad[k * hop:k * hop + n_fft]
        raw_rms.append(float(np.sqrt(np.mean(fr ** 2) + 1e-12)))
    raw_rms = np.array(raw_rms)
    max_fr_rms = float(np.max(raw_rms) + 1e-12)
    active_thresh = max(10.0 ** (-48.0 / 20.0), max_fr_rms * (10.0 ** (-22.0 / 20.0)))
    active_mask = raw_rms >= active_thresh
    if not np.any(active_mask):
        active_mask = raw_rms >= max_fr_rms * 0.25

    active_rms = float(np.sqrt(np.mean(raw_rms[active_mask] ** 2) + 1e-12))
    active_rms_db = 20.0 * math.log10(active_rms)

    # Bandpass for cleaner autocorrelation F0
    nyq = sr / 2.0
    b, a = butter(2, [65.0 / nyq, 900.0 / nyq], btype="band")
    seg_bp = filtfilt(b, a, seg_pad) if len(seg_pad) > 24 else seg_pad

    # Band-energy room-acoustics / mic-distance profile (speaker-appropriate body warmth vs 1-4 kHz room presence)
    m_all = (freqs >= 80.0) & (freqs <= 10000.0)
    m_low = (freqs >= 80.0) & (freqs < 250.0) if speaker == "narrator" else (freqs >= 200.0) & (freqs < 550.0)
    m_mid = (freqs >= 1000.0) & (freqs < 4000.0)
    frame_low_db = []
    frame_mid_db = []

    for k in np.where(active_mask)[0]:
        fr = seg_pad[k * hop:k * hop + n_fft] * win
        spec = np.abs(rfft(fr))
        power = spec ** 2 + 1e-12
        # Spectral centroid (voiced speech range 120 - 8000 Hz)
        m_band = (freqs >= 120.0) & (freqs <= 8000.0)
        cent = float(np.sum(freqs[m_band] * spec[m_band]) / (np.sum(spec[m_band]) + 1e-12))
        frame_cent.append(cent)
        p_tot = float(np.sum(power[m_all]) + 1e-12)
        frame_low_db.append(10.0 * math.log10(float(np.sum(power[m_low]) + 1e-12) / p_tot))
        frame_mid_db.append(10.0 * math.log10(float(np.sum(power[m_mid]) + 1e-12) / p_tot))

        # Log-Mel + MFCC (1..20, excluding c0 loudness so embedding tracks TIMBRE not volume!)
        mel_e = np.log(np.dot(_MEL_FB, power) + 1e-10)
        mfcc = dct(mel_e, type=2, norm="ortho")[1:21]
        frame_mfcc.append(mfcc)

        # Autocorrelation F0 on bandpassed frame
        fr_bp = seg_bp[k * hop:k * hop + n_fft] * win
        ac = np.correlate(fr_bp, fr_bp, mode="full")[n_fft - 1:]
        if ac[0] > 1e-10 and lag_hi < len(ac):
            ac_norm = ac / ac[0]
            sub = ac_norm[lag_lo:lag_hi + 1]
            pk_i = int(np.argmax(sub))
            if sub[pk_i] > 0.42:  # strongly voiced frame
                lag = lag_lo + pk_i
                # Parabolic refinement
                if 0 < pk_i < len(sub) - 1:
                    y0, y1, y2 = sub[pk_i - 1], sub[pk_i], sub[pk_i + 1]
                    denom = (y0 - 2 * y1 + y2)
                    if abs(denom) > 1e-9:
                        lag += 0.5 * (y0 - y2) / denom
                frame_f0.append(sr / lag)

    f0_med = float(np.median(frame_f0)) if frame_f0 else 0.0
    f0_iqr = float(np.percentile(frame_f0, 75) - np.percentile(frame_f0, 25)) if len(frame_f0) >= 4 else 0.0
    cent_med = float(np.median(frame_cent)) if frame_cent else 0.0

    # Speaker timbre embedding: mean + 0.35*std of MFCC[1..20] + normalized log-F0 + log-centroid
    emb = None
    if frame_mfcc:
        M = np.vstack(frame_mfcc)
        mu = np.mean(M, axis=0)
        sd = np.std(M, axis=0) * 0.35
        # Pitch & centroid cues scaled moderately so timbre dominates but register shifts show up
        f0_feat = (math.log2(max(60.0, f0_med) / 160.0) * 3.0) if f0_med > 0 else 0.0
        c_feat = math.log2(max(300.0, cent_med) / 1800.0) * 1.5
        vec = np.concatenate([mu, sd, [f0_feat, c_feat]])
        norm = float(np.linalg.norm(vec) + 1e-12)
        emb = (vec / norm).tolist()

    low_med = float(np.median(frame_low_db)) if frame_low_db else 0.0
    mid_med = float(np.median(frame_mid_db)) if frame_mid_db else 0.0

    return {
        "dur": round(len(seg) / sr, 3),
        "active_rms_db": round(active_rms_db, 2),
        "peak_db": round(peak_db, 2),
        "f0_med": round(f0_med, 1),
        "f0_iqr": round(f0_iqr, 1),
        "centroid_hz": round(cent_med, 0),
        "low_band_db": round(low_med, 1),
        "mid_band_db": round(mid_med, 1),
        "room_tilt_db": round(low_med - mid_med, 1),
        "embedding": emb,
    }


def cosine(a: np.ndarray, b: np.ndarray) -> float:
    return float(np.dot(a, b) / ((np.linalg.norm(a) * np.linalg.norm(b)) + 1e-12))


def evaluate_phrases(records: list[dict]) -> dict:
    """Compute per-speaker baselines, speaker-embedding similarity, and PASS/WARN/FAIL flags."""
    by_spk = {}
    for r in records:
        by_spk.setdefault(r["speaker"], []).append(r)

    # Apply standard Cepstral Mean Normalization (subtract shared studio-room mean
    # across conversational phrases) so speaker cosine similarity tracks vocal tract
    # identity rather than shared room/EQ tilt.
    all_conv_embs = [
        np.array(r["embedding"])
        for r in records
        if r["embedding"] is not None and r["id"] not in EXPRESSIVE_SOFT_IDS
    ]
    global_mean = np.mean(all_conv_embs, axis=0) if len(all_conv_embs) >= 6 else np.zeros(42)

    def _cmn(raw_emb) -> np.ndarray:
        v = np.array(raw_emb) - global_mean
        return v / (np.linalg.norm(v) + 1e-12)

    baselines = {}
    centroids = {}
    for spk, items in by_spk.items():
        # Exclude deliberate whispers from conversational baseline
        conv = [x for x in items if x["id"] not in EXPRESSIVE_SOFT_IDS] or items
        rms_vals = [x["active_rms_db"] for x in conv if x["active_rms_db"] > -60]
        f0_vals = [x["f0_med"] for x in conv if x["f0_med"] > 0]
        cent_vals = [x["centroid_hz"] for x in conv if x["centroid_hz"] > 0]
        embs = [_cmn(x["embedding"]) for x in conv if x["embedding"] is not None]
        centroid = np.mean(embs, axis=0) if embs else None
        if centroid is not None:
            centroid = centroid / (np.linalg.norm(centroid) + 1e-12)
            centroids[spk] = centroid
        low_vals = [x["low_band_db"] for x in conv if "low_band_db" in x]
        mid_vals = [x["mid_band_db"] for x in conv if "mid_band_db" in x]
        takes_used = sorted({x.get("take", "") for x in items if x.get("take")})
        baselines[spk] = {
            "count": len(items),
            "takes_used": takes_used,
            "single_take_ok": len(takes_used) <= 1,
            "median_rms_db": round(float(np.median(rms_vals)), 2) if rms_vals else -99.0,
            "rms_std_db": round(float(np.std(rms_vals)), 2) if rms_vals else 0.0,
            "median_f0_hz": round(float(np.median(f0_vals)), 1) if f0_vals else 0.0,
            "median_centroid_hz": round(float(np.median(cent_vals)), 0) if cent_vals else 0.0,
            "median_low_db": round(float(np.median(low_vals)), 1) if low_vals else 0.0,
            "median_mid_db": round(float(np.median(mid_vals)), 1) if mid_vals else 0.0,
        }

    # Inter-speaker separation matrix
    sep_matrix = {}
    for s1, c1 in centroids.items():
        sep_matrix[s1] = {s2: round(cosine(c1, c2), 4) for s2, c2 in centroids.items()}

    # Evaluate each phrase
    flags_summary = {"PASS": 0, "WARN": 0, "FAIL": 0}
    for idx, r in enumerate(records):
        spk = r["speaker"]
        b = baselines[spk]
        is_soft = r["id"] in EXPRESSIVE_SOFT_IDS
        rms_delta = round(r["active_rms_db"] - b["median_rms_db"], 2)
        f0_ratio = ((r["f0_med"] - b["median_f0_hz"]) / b["median_f0_hz"]) if (r["f0_med"] > 0 and b["median_f0_hz"] > 0) else 0.0
        cent_ratio = ((r["centroid_hz"] - b["median_centroid_hz"]) / b["median_centroid_hz"]) if (r["centroid_hz"] > 0 and b["median_centroid_hz"] > 0) else 0.0

        sim_own = 0.0
        sim_other_max = 0.0
        closest_other = ""
        if r["embedding"] is not None and spk in centroids:
            v = _cmn(r["embedding"])
            sim_own = cosine(v, centroids[spk])
            for o_spk, o_c in centroids.items():
                if o_spk != spk:
                    s = cosine(v, o_c)
                    if s > sim_other_max:
                        sim_other_max = s
                        closest_other = o_spk
        margin = sim_own - sim_other_max

        reasons = []
        status = "PASS"
        if is_soft:
            if r["active_rms_db"] < b["median_rms_db"] - 14.0:
                status = "FAIL"
                reasons.append(f"soft_too_quiet({rms_delta:+.1f}dB)")
        else:
            if abs(rms_delta) > 4.2:
                status = "FAIL"
                reasons.append(f"rms_outlier({rms_delta:+.1f}dB)")
            elif abs(rms_delta) > 3.2:
                status = "WARN" if status == "PASS" else status
                reasons.append(f"rms_drift({rms_delta:+.1f}dB)")
            if abs(f0_ratio) > 0.28 and r["dur"] >= 0.65:
                status = "WARN" if status == "PASS" else status
                reasons.append(f"f0_shift({f0_ratio:+.0%})")
            if abs(cent_ratio) > 0.42 and r["dur"] >= 0.65:
                status = "WARN" if status == "PASS" else status
                reasons.append(f"timbre_shift({cent_ratio:+.0%})")
            # Single-session room-acoustics provenance guard (no cross-session pickup splices!)
            if len(b.get("takes_used", [])) > 1 and r.get("take") and r["take"] != b["takes_used"][0]:
                status = "FAIL"
                reasons.append(f"cross_session_splice({r['take']})")
            low_dev = r.get("low_band_db", 0.0) - b.get("median_low_db", 0.0)
            mid_dev = r.get("mid_band_db", 0.0) - b.get("median_mid_db", 0.0)
            if r["dur"] >= 0.90 and (abs(low_dev) > 5.5 or abs(mid_dev) > 5.5):
                status = "WARN" if status == "PASS" else status
                reasons.append(f"room_shift(lo={low_dev:+.1f},mid={mid_dev:+.1f}dB)")
            if r["embedding"] is not None:
                if margin < 0.05 and r["dur"] >= 0.55:
                    status = "FAIL"
                    reasons.append(f"voice_bleed_vs_{closest_other}(m={margin:+.3f})")
                elif sim_own < 0.25 and r["dur"] >= 0.65:
                    status = "FAIL"
                    reasons.append(f"low_id_sim({sim_own:.3f})")
                elif sim_own < 0.42 and r["dur"] >= 0.65:
                    status = "WARN" if status == "PASS" else status
                    reasons.append(f"id_drift({sim_own:.3f})")

        # Adjacent-turn loudness jump check within the same scene
        turn_jump = 0.0
        if idx > 0 and r.get("scene") == records[idx - 1].get("scene"):
            prev = records[idx - 1]
            if r["id"] not in EXPRESSIVE_SOFT_IDS and prev["id"] not in EXPRESSIVE_SOFT_IDS:
                turn_jump = round(r["active_rms_db"] - prev["active_rms_db"], 2)
                if abs(turn_jump) > 5.5:
                    status = "FAIL"
                    reasons.append(f"scene_jump({turn_jump:+.1f}dB)")
                elif abs(turn_jump) > 4.2:
                    status = "WARN" if status == "PASS" else status
                    reasons.append(f"scene_step({turn_jump:+.1f}dB)")

        r["rms_delta_db"] = rms_delta
        r["sim_own"] = round(sim_own, 4)
        r["sim_margin"] = round(margin, 4)
        r["turn_jump_db"] = turn_jump
        r["status"] = status
        r["reasons"] = reasons
        flags_summary[status] += 1

    # Strip raw embeddings from JSON output for cleanliness
    clean_records = [{k: v for k, v in r.items() if k != "embedding"} for r in records]

    # 3-Tier Age / Pitch Ladder Gate: Narrator (adult) < Pip (older kid, Blue) < Kit (younger kid, Red)
    age_ladder = {"checked": False, "passed": True, "detail": ""}
    if all(s in baselines for s in ("narrator", "pip", "kit")):
        f_nar = baselines["narrator"]["median_f0_hz"]
        f_pip = baselines["pip"]["median_f0_hz"]
        f_kit = baselines["kit"]["median_f0_hz"]
        ok = (f_nar < f_pip) and (f_pip < f_kit)
        age_ladder = {
            "checked": True,
            "passed": ok,
            "narrator_f0_hz": f_nar,
            "pip_f0_hz": f_pip,
            "kit_f0_hz": f_kit,
            "detail": f"narrator({f_nar:.1f}Hz) < pip({f_pip:.1f}Hz) < kit({f_kit:.1f}Hz)",
        }
        if not ok:
            flags_summary["FAIL"] += 1
    elif all(s in baselines for s in ("pip", "kit")):
        f_pip = baselines["pip"]["median_f0_hz"]
        f_kit = baselines["kit"]["median_f0_hz"]
        ok = f_pip < f_kit
        age_ladder = {
            "checked": True,
            "passed": ok,
            "pip_f0_hz": f_pip,
            "kit_f0_hz": f_kit,
            "detail": f"pip({f_pip:.1f}Hz) < kit({f_kit:.1f}Hz)",
        }
        if not ok:
            flags_summary["FAIL"] += 1

    return {
        "summary": flags_summary,
        "age_ladder": age_ladder,
        "baselines": baselines,
        "inter_speaker_cosine": sep_matrix,
        "phrases": clean_records,
    }


def export_character_reels(audio: np.ndarray, sr: int, phrases: list[dict], out_prefix: str = ""):
    """Stitch per-character back-to-back ear reels + Spread 12->13 seam preview."""
    gap = np.zeros(int(0.35 * sr), dtype=np.float64)
    reel_info = {}
    for spk in ("narrator", "pip", "kit"):
        parts = []
        cues = []
        t_cur = 0.0
        for p in phrases:
            if p["speaker"] != spk:
                continue
            i0 = max(0, int(p["clip_start"] * sr))
            i1 = min(len(audio), int(p["clip_end"] * sr))
            seg = audio[i0:i1]
            cues.append({
                "id": p["id"],
                "reel_start": round(t_cur, 2),
                "reel_end": round(t_cur + len(seg) / sr, 2),
                "text": p.get("canon", p.get("text", "")),
                "status": p.get("status", "?"),
                "rms_db": p.get("active_rms_db"),
            })
            parts.extend([seg, gap])
            t_cur += len(seg) / sr + len(gap) / sr
        if not parts:
            continue
        full = np.concatenate(parts)
        wav_p = os.path.join(AUDIT_DIR, f"{out_prefix}reel_{spk}.wav")
        mp3_p = os.path.join(AUDIT_DIR, f"{out_prefix}reel_{spk}.mp3")
        wavfile.write(wav_p, sr, np.clip(full, -0.99, 0.99).astype(np.float32))
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", wav_p, "-b:a", "192k", mp3_p], check=True)
        reel_info[spk] = {"mp3": mp3_p, "dur": round(len(full) / sr, 2), "cues": cues}
    return reel_info


def score_raw_takes():
    """Score all whole-script single takes (narrator_t*, dialogue_t*) so we pick the strongest clean take."""
    print("=== RAW WHOLE-SCRIPT SINGLE-TAKE SCORING ===")
    for stream in ("narrator", "dialogue"):
        print(f"\n--- STREAM: {stream} ---")
        for t in (1, 2, 3):
            name = f"{stream}_t{t}"
            meta_p = os.path.join(TAKES_DIR, f"{name}.meta.json")
            wav_p = os.path.join(TAKES_DIR, f"{name}.wav")
            if not os.path.exists(meta_p):
                continue
            with open(meta_p) as f:
                meta = json.load(f)
            sr, data = read_mono_f64(wav_p)
            recs = []
            for turn in meta["turns"]:
                if turn["id"].startswith("_warmup"):
                    continue
                i0 = int(turn["start"] * sr)
                i1 = int(turn["end"] * sr)
                m = analyze_clip(data[i0:i1], sr, turn["speaker"])
                m.update({"id": turn["id"], "speaker": turn["speaker"], "take": name, "scene": stream, "text": turn["text"]})
                recs.append(m)
            res = evaluate_phrases(recs)
            summ = res["summary"]
            rms_by_spk = {k: f"{v['median_rms_db']:.1f}±{v['rms_std_db']:.1f}" for k, v in res["baselines"].items()}
            print(f"  {name}: dur={meta['duration']:5.2f}s | words={meta.get('word_count',0):3d} | PASS={summ['PASS']:2d} WARN={summ['WARN']:2d} FAIL={summ['FAIL']:2d} | RMS={rms_by_spk}")
            for r in res["phrases"]:
                if r["status"] != "PASS":
                    print(f"      [{r['status']}] {r['id']:15s} ({r['speaker']:8s}) RMS={r['active_rms_db']:6.1f} F0={r['f0_med']:5.0f}Hz sim={r['sim_own']:.3f} m={r['sim_margin']:+.3f} -> {', '.join(r['reasons'])}")


def audit_assembled(wav_name: str = "_v_pol.wav"):
    """Full audit on assembled voice stem + timing.json; writes JSON report + 3 character ear reels."""
    timing_p = os.path.join(AUDIO_DIR, "timing.json")
    wav_p = os.path.join(AUDIO_DIR, wav_name)
    if not os.path.exists(wav_p):
        wav_p = os.path.join(AUDIO_DIR, "voice_assembled.wav")
    with open(timing_p) as f:
        timing = json.load(f)
    sr, data = read_mono_f64(wav_p)

    records = []
    for pid, p in timing["phrases"].items():
        i0 = max(0, int(p["start"] * sr))
        i1 = min(len(data), int(p["end"] * sr))
        m = analyze_clip(data[i0:i1], sr, p["speaker"])
        m.update({
            "id": pid,
            "scene": p["scene"],
            "speaker": p["speaker"],
            "take": p.get("take", ""),
            "canon": p["canon"],
            "start": p["start"],
            "end": p["end"],
            "clip_start": p["clip_start"],
            "clip_end": p["clip_end"],
        })
        records.append(m)

    report = evaluate_phrases(records)
    reels = export_character_reels(data, sr, report["phrases"])
    report["source_wav"] = wav_p
    report["reels"] = {k: {"mp3": v["mp3"], "dur": v["dur"], "count": len(v["cues"])} for k, v in reels.items()}

    out_json = os.path.join(AUDIT_DIR, "voice_consistency_report.json")
    with open(out_json, "w") as f:
        json.dump(report, f, indent=2)
    with open(os.path.join(AUDIT_DIR, "reel_cues.json"), "w") as f:
        json.dump(reels, f, indent=2)

    print(f"\n=== VOICE CONSISTENCY AUDIT ({os.path.basename(wav_p)}) ===")
    print("Summary:", report["summary"])
    al = report.get("age_ladder", {})
    if al.get("checked"):
        print(f"Age/Pitch Ladder: {'PASS' if al['passed'] else 'FAIL'} — {al['detail']}")
    print("\nSpeaker Baselines:")
    for spk, b in report["baselines"].items():
        tk = ",".join(b.get("takes_used", [])) or "?"
        print(
            f"  {spk:9s} (n={b['count']:2d}, takes={tk}): RMS={b['median_rms_db']:6.2f} dB (std {b['rms_std_db']:.2f}) "
            f"| F0={b['median_f0_hz']:5.1f} Hz | Room(lo={b['median_low_db']:5.1f},mid={b['median_mid_db']:5.1f} dB)"
        )
    print("\nInter-Speaker Embedding Cosine Similarity (lower off-diagonal = cleaner separation):")
    for s1, row in report["inter_speaker_cosine"].items():
        print(f"  {s1:9s}: " + "  ".join(f"{s2}={val:.3f}" for s2, val in row.items()))

    print("\nPer-Phrase Table:")
    for r in report["phrases"]:
        mark = "OK  " if r["status"] == "PASS" else (f"{r['status']:4s}")
        rsn = ("  <-- " + ", ".join(r["reasons"])) if r["reasons"] else ""
        print(
            f"  [{mark}] {r['id']:15s} | {r['speaker']:8s} | RMS {r['active_rms_db']:6.2f} ({r['rms_delta_db']:+5.1f}) "
            f"| PK {r['peak_db']:6.1f} | F0 {r['f0_med']:5.0f}Hz | sim={r['sim_own']:.3f} m={r['sim_margin']:+.3f}{rsn}"
        )
    print(f"\nSaved report -> {out_json}")
    for spk, info in report["reels"].items():
        print(f"Saved ear reel -> {info['mp3']} ({info['dur']}s, {info['count']} lines)")
    if report["summary"]["FAIL"] > 0:
        raise SystemExit(f"Voice consistency audit FAILED ({report['summary']['FAIL']} fail(s))")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["takes", "assembled"], default="assembled")
    ap.add_argument("--wav", default="_v_pol.wav", help="Voice stem inside film/out/audio/ for assembled mode")
    args = ap.parse_args()
    if args.mode == "takes":
        score_raw_takes()
    else:
        audit_assembled(args.wav)


if __name__ == "__main__":
    main()
