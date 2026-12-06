#!/usr/bin/env python3
"""
Compose the harmonically unified D-major / 72 BPM score for "Short Big Words: It's Getting Dark"
locked directly to film/out/audio/timing.json:
  - Cue A (~103s): Single unified ElevenLabs Music composition_plan (Section 1: Felt Piano + Nylon Guitar
                   for Opening & Visual Rule; Section 2: Same D-major 72 BPM adding gentle dry acoustic
                   pizzicato strings for Q&A Loop, ending on a soft sustained solo D-major felt-piano chord).
  - Cue B (~26s):  Enters out of silence on "Oh—look!" in D major / 72 BPM: intimate felt piano +
                   delicate sparse celesta sparkles blooming for Fireflies & Five-Word Sentence, fading to rest.
  - Cue C (~26s):  True motivic reprise sliced bar-aligned from Cue A's actual recorded opening motif
                   during mastering (100% identical key, timbre, melody, and studio room!).
"""
import json
import os
import subprocess
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.abspath(__file__))
AUDIO_DIR = os.path.join(ROOT, "out", "audio")
MUSIC_DIR = os.path.join(AUDIO_DIR, "music")
os.makedirs(MUSIC_DIR, exist_ok=True)


def call_music_api(payload: dict, out_name: str, key: str):
    req = urllib.request.Request(
        "https://api.elevenlabs.io/v1/music?output_format=mp3_44100_192",
        data=json.dumps(payload).encode(),
        headers={"xi-api-key": key, "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            data = r.read()
    except urllib.error.HTTPError as e:
        err_body = e.read().decode(errors="replace")
        raise RuntimeError(f"Music API {out_name} failed ({e.code}): {err_body}")

    mp3_p = os.path.join(MUSIC_DIR, f"{out_name}.mp3")
    wav_p = os.path.join(MUSIC_DIR, f"{out_name}.wav")
    with open(mp3_p, "wb") as f:
        f.write(data)
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error", "-i", mp3_p,
            "-af", "aresample=48000:resampler=soxr:precision=28",
            "-ac", "2", "-c:a", "pcm_f32le", wav_p,
        ],
        check=True,
    )
    print(f"Music [{out_name}] -> {len(data)} bytes -> {mp3_p}")
    return mp3_p, wav_p


def main():
    key = os.environ["ELEVENLABS_API_KEY"]
    with open(os.path.join(AUDIO_DIR, "timing.json")) as f:
        timing = json.load(f)

    act1_ms = int(round(timing["music"]["cue_a"]["act2_start"] * 1000))          # ~58676 ms
    cue_a_end_ms = int(round(timing["music"]["cue_a"]["end"] * 1000))            # ~102335 ms
    act2_ms = max(15000, cue_a_end_ms - act1_ms)                                 # ~43659 ms
    cue_b_ms = int(round((timing["music"]["cue_b"]["dur"] + 2.0) * 1000))        # ~26210 ms

    # First check /v1/music/plan or build clean composition_plan directly; fallback to prompt if schema differs
    cue_a_plan = {
        "composition_plan": {
            "positive_global_styles": [
                "D major", "72 BPM", "intimate close-miked felt upright piano",
                "gentle acoustic children's picture-book chamber lullaby",
                "spacious sparse arrangement with quiet room air for spoken narration",
                "warm acoustic wood resonance", "instrumental only",
            ],
            "negative_global_styles": [
                "vocals", "singing", "humming", "choir", "voice", "drums",
                "percussion", "electronic synth", "loud crescendo", "rock", "pop beat",
            ],
            "sections": [
                {
                    "section_name": "Act I - Dusk Play and Curiosity",
                    "positive_local_styles": [
                        "warm felt upright piano with delicate fingerpicked nylon acoustic guitar",
                        "tender unhurried waltz-like bedtime warmth", "gentle memorable simple melody",
                    ],
                    "negative_local_styles": ["staccato", "pizzicato", "hurried", "dense"],
                    "duration_ms": act1_ms,
                    "lines": [],
                },
                {
                    "section_name": "Act II - Playful Puzzle Loop and Soft Resolve",
                    "positive_local_styles": [
                        "same felt upright piano and nylon guitar joined by light smiling dry acoustic pizzicato cello",
                        "gentle curious storybook wonder", "slowing softly at the very end onto a single sustained D major piano chord fading into silence",
                    ],
                    "negative_local_styles": ["tense", "dramatic", "chaotic", "loud"],
                    "duration_ms": act2_ms,
                    "lines": [],
                },
            ],
        },
        "respect_sections_durations": True,
    }

    try:
        call_music_api(cue_a_plan, "cue_a_d_major", key)
    except RuntimeError as e:
        print("composition_plan note:", e)
        print("Falling back to force_instrumental unified D-major 72 BPM prompt for Cue A...")
        fallback_a = {
            "prompt": (
                "Pure instrumental intimate minimalist children's picture-book score in D major at 72 BPM. "
                "First minute: warm close-miked felt upright piano with gentle fingerpicked nylon acoustic guitar, "
                "tender unhurried memorable bedtime melody leaving generous quiet air for spoken narration. "
                "Final 45 seconds: seamlessly joined by very light playful dry acoustic pizzicato strings for a "
                "curious smiling storybook puzzle feel, gently slowing at the end onto a single warm sustained "
                "D major felt piano chord fading into quiet rest. No vocals, no drums, no percussion, no synth."
            ),
            "music_length_ms": act1_ms + act2_ms,
            "force_instrumental": True,
        }
        call_music_api(fallback_a, "cue_a_d_major", key)

    cue_b_payload = {
        "prompt": (
            "Pure instrumental intimate twilight wonder miniature in D major at 72 BPM matching a close-miked "
            "felt upright piano and nylon guitar chamber lullaby. Opens softly with delicate warm celesta "
            "firefly sparkles over tender sparse felt piano chords in D major, shimmering gently with peaceful "
            "bedtime awe, leaving generous quiet air for spoken narration, resolving warmly onto a quiet sustained "
            "D major chord fading gently to silence. No vocals, no humming, no drums, no percussion, no synth."
        ),
        "music_length_ms": cue_b_ms,
        "force_instrumental": True,
    }
    call_music_api(cue_b_payload, "cue_b_fireflies", key)


if __name__ == "__main__":
    main()
