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
import os

from harness_audio.audit import analyze_clip, evaluate_clips, export_ear_reels
from harness_audio.dsp import load_audio_f64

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
# Body-warmth band for the room-acoustics profile: an adult chest register vs a child's
LOW_BANDS = {"narrator": (80.0, 250.0)}
CHILD_LOW_BAND = (200.0, 550.0)
# 3-Tier Age / Pitch Ladder Gate: Narrator (adult) < Pip (older kid, Blue) < Kit (younger kid, Red)
PITCH_LADDER = ["narrator", "pip", "kit"]


def analyze(seg, speaker: str) -> dict:
    """Shared per-phrase fingerprint with this cast's pitch and body bands."""
    return analyze_clip(
        seg,
        sr=SR,
        f0_band=F0_BANDS.get(speaker, (80.0, 420.0)),
        low_band=LOW_BANDS.get(speaker, CHILD_LOW_BAND),
    )


def evaluate_phrases(records: list[dict]) -> dict:
    """Score phrases with the shared evaluator, under the report keys the film has always written."""
    report = evaluate_clips(records, pitch_ladder=PITCH_LADDER, soft_ids=EXPRESSIVE_SOFT_IDS)
    report["age_ladder"] = report.pop("pitch_ladder")
    report["phrases"] = report.pop("clips")
    return report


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
            sr, data = SR, load_audio_f64(wav_p, sr=SR, stereo=False)
            recs = []
            for turn in meta["turns"]:
                if turn["id"].startswith("_warmup"):
                    continue
                i0 = int(turn["start"] * sr)
                i1 = int(turn["end"] * sr)
                m = analyze(data[i0:i1], turn["speaker"])
                m.update({"id": turn["id"], "speaker": turn["speaker"], "take": name, "scene": stream, "text": turn["text"]})
                recs.append(m)
            res = evaluate_phrases(recs)
            summ = res["summary"]
            rms_by_spk = {k: f"{v['median_rms_db']:.1f}±{v['rms_std_db']:.1f}" for k, v in res["baselines"].items()}
            dur = meta.get("duration_sec", meta.get("duration", 0.0))
            print(f"  {name}: dur={dur:5.2f}s | words={meta.get('word_count',0):3d} | PASS={summ['PASS']:2d} WARN={summ['WARN']:2d} FAIL={summ['FAIL']:2d} | RMS={rms_by_spk}")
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
    sr, data = SR, load_audio_f64(wav_p, sr=SR, stereo=False)

    records = []
    for pid, p in timing["phrases"].items():
        i0 = max(0, int(p["start"] * sr))
        i1 = min(len(data), int(p["end"] * sr))
        m = analyze(data[i0:i1], p["speaker"])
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
            # The ear reel plays the whole placed clip, breaths and tails included.
            "_audio": data[max(0, int(p["clip_start"] * sr)):min(len(data), int(p["clip_end"] * sr))],
        })
        records.append(m)

    report = evaluate_phrases(records)
    reels = export_ear_reels(records, AUDIT_DIR, sr=sr)
    report["source_wav"] = wav_p
    report["reels"] = {k: {"mp3": v["mp3"], "dur": v["dur"], "count": v["count"]} for k, v in reels.items()}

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
