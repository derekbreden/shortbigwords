#!/usr/bin/env python3
"""
Whole-Script Single-Take ElevenLabs eleven_v4 Studio Recording Harness for
"Short Big Words: It's Getting Dark".

3-Tier Age & Voice Cast Ladder (Narrator > Older-Kid Blue > Younger-Kid Red):
  - narrator : Roger - Calm, Clear and Neutral      (1L0ubPimgT4w6tFx3EmH)  ~134 Hz adult storyteller
  - pip      : Teddy Twinkle - Cute Cartoon         (XjGYkUkzth8BPs29fmcV)  ~200 Hz older kid (~10 yr boy, blue beanie)
  - kit      : Emma - Adorable and Upbeat           (pPdl9cQBQq4p6mRkZy2Z)  ~280 Hz younger kid (~6-7 yr sesquipedalian, red scarf)

Architectural Rule (Zero Room-Acoustics Splices):
  Never splice isolated pickup calls into the middle of a character's lines —
  separate ElevenLabs calls synthesize slightly different virtual microphone
  distance and room resonance. Instead, each voice stream is recorded as ONE
  single unbroken take (prefixed by one throwaway warm-up line trimmed on slice):
    - `narrator` : All 16 Narrator (Roger) lines in ONE continuous studio room (~30s).
    - `dialogue` : All 34 Pip (Teddy) + Kit (Emma) lines in ONE continuous multi-voice
                   /v1/text-to-dialogue session (~55s) — one room, relaxed backyard-dusk
                   Weston Woods chemistry, zero act-boundary splices.

If any single line needs redoing, re-record that whole stream (`--stream narrator`
or `--stream dialogue`) rather than patching a single line from a separate session.

Usage:
  lockbox run -e elevenlabs -- video-python film/record_voice.py --stream dialogue --takes 3
"""
import argparse
import base64
import json
import os
import shutil
import subprocess
import urllib.request

MODEL_ID = "eleven_v4"
CAST = {
    "narrator": {
        "name": "Roger - Calm, Clear and Neutral",
        "voice_id": "1L0ubPimgT4w6tFx3EmH",
    },
    "pip": {
        "name": "Teddy Twinkle - Cute Cartoon",
        "voice_id": "XjGYkUkzth8BPs29fmcV",
    },
    "kit": {
        "name": "Emma - Adorable and Upbeat",
        "voice_id": "pPdl9cQBQq4p6mRkZy2Z",
    },
}

ROOT = os.path.dirname(os.path.abspath(__file__))
TAKES_DIR = os.path.join(ROOT, "out", "audio", "takes_single")
os.makedirs(TAKES_DIR, exist_ok=True)
MODAL_WHISPER = shutil.which("modal-whisper") or os.path.expanduser("~/.local/bin/modal-whisper")
MLX_WHISPER = os.path.expanduser("~/.local/share/harness/video-venv/bin/mlx_whisper")

# Stream 1: ALL 16 Narrator (Roger) lines in ONE continuous take (1 warm-up line discarded on slice)
NARRATOR_TURNS = [
    {"id": "_warmup_nar",    "speaker": "narrator", "text": "[warm, conversational] Let's read a story together."},
    {"id": "p01_title",      "speaker": "narrator", "text": "[warm, conversational] It's Getting Dark."},
    {"id": "p01_author",     "speaker": "narrator", "text": "[warm, conversational] By Derek Bredensteiner."},
    {"id": "p01_dedication", "speaker": "narrator", "text": "[quiet, warm smile] For Elliott, who asks good questions."},
    {"id": "p02_outloud",    "speaker": "narrator", "text": "[warm, conversational] Some things we say out loud, like..."},
    {"id": "p02_inside",     "speaker": "narrator", "text": "[warm, conversational] Some things stay inside our heads."},
    {"id": "p02_likethis",   "speaker": "narrator", "text": "[warm, playful] Like this..."},
    {"id": "p02_badoink",    "speaker": "narrator", "text": "[hushed, tiny playful whisper] b'doink... b'doink... b'doink."},
    {"id": "p03_q_pip",      "speaker": "narrator", "text": "[warm, curious] And what's he thinking about there?"},
    {"id": "p03_a_sunset",   "speaker": "narrator", "text": "[warm, conversational] It's a sunset."},
    {"id": "p03_q_kit",      "speaker": "narrator", "text": "[warm, curious] And what's this guy thinking about?"},
    {"id": "p03_a_house",    "speaker": "narrator", "text": "[warm, gentle smile] Ah, that's a house."},
    {"id": "p04_his_house",  "speaker": "narrator", "text": "[warm, conversational] Maybe it's his house."},
    {"id": "p04_q_doing",    "speaker": "narrator", "text": "[warm, curious] What's he doing?"},
    {"id": "p04_walking",    "speaker": "narrator", "text": "[warm, observant] He's walking away."},
    {"id": "p08_pop",        "speaker": "narrator", "text": "[playful, tiny whisper] Pop!"},
    {"id": "p10_pop",        "speaker": "narrator", "text": "[playful, tiny whisper] Pop!"},
]

# Stream 2: ALL 34 Pip (older-kid Blue, Teddy) + Kit (younger-kid Red, Emma) dialogue lines
# in ONE unbroken multi-voice take, directed for relaxed Weston Woods backyard-dusk warmth.
DIALOGUE_TURNS = [
    {"id": "_warmup_dlg",    "speaker": "kit", "text": "[warm, conversational] Hey, want to play catch outside?"},
    {"id": "p02_catch",      "speaker": "pip", "text": "[warm, easy, playful] Catch!"},
    {"id": "p03_dark",       "speaker": "pip", "text": "[warm, relaxed, casual] It's getting dark."},
    {"id": "p04_wait",       "speaker": "kit", "text": "[soft, curious] Wait."},
    {"id": "p04_whysay",     "speaker": "kit", "text": "[earnest, curious, thoughtful] Why did you say that?"},
    {"id": "p05_whyask",     "speaker": "pip", "text": "[warm, easygoing, curious] Why do you ask?"},
    {"id": "p05_clarify",    "speaker": "kit", "text": "[earnest, innocent, clear] To clarify."},
    {"id": "p05_whyclar",    "speaker": "pip", "text": "[warm, curious, smiling] Why clarify?"},
    {"id": "p05_assume",     "speaker": "kit", "text": "[earnest, clear, sincere] I don't assume to know."},
    {"id": "p06_whatdont",   "speaker": "pip", "text": "[warm, gentle curiosity] What don't you know?"},
    {"id": "p06_intend",     "speaker": "kit", "text": "[earnest, clear] What you intend."},
    {"id": "p06_whatdo",     "speaker": "pip", "text": "[warm, playfully puzzled] What do I intend?"},
    {"id": "p06_asking",     "speaker": "kit", "text": "[bright, earnest, playful] That's what I'm asking!"},
    {"id": "p07_help",       "speaker": "kit", "text": "[gentle, earnest, polite] Help me clarify."},
    {"id": "p07_inside",     "speaker": "kit", "text": "[gentle, earnest, curious] Did you intend to imply it's time to go inside?"},
    {"id": "p08_no",         "speaker": "pip", "text": "[warm, reassuring, friendly] No, we don't have to go in yet."},
    {"id": "p08_phew",       "speaker": "kit", "text": "[soft, relieved] Phew..."},
    {"id": "p08_wait",       "speaker": "kit", "text": "[soft, curious] Wait."},
    {"id": "p09_flash",      "speaker": "kit", "text": "[earnest, curious] Did you intend to imply we need a flashlight?"},
    {"id": "p10_no",         "speaker": "pip", "text": "[warm, easygoing, friendly] No, I can still see it fine."},
    {"id": "p10_anything",   "speaker": "kit", "text": "[soft, earnest curiosity] Wait... did you intend to imply anything... at all?"},
    {"id": "p11_no",         "speaker": "pip", "text": "[warm, amused, friendly] No! I didn't intend to imply."},
    {"id": "p11_saw",        "speaker": "pip", "text": "[warm, relaxed, casual] I just said what I saw."},
    {"id": "p11_ohlook",     "speaker": "pip", "text": "[warm, gentle wonder] Oh, look!"},
    {"id": "p12_fireflies",  "speaker": "pip", "text": "[warm, delighted wonder] Fireflies!"},
    {"id": "p12_good_in",    "speaker": "pip", "text": "[warm, smiling] Good thing you didn't go inside."},
    {"id": "p12_good_ass",   "speaker": "kit", "text": "[soft, warm smile] Good thing I didn't assume."},
    {"id": "p13_whyask",     "speaker": "pip", "text": "[warm, gently curious] Why do you ask?"},
    {"id": "p13_seed_full",  "speaker": "kit", "text": "[earnest, proud, clear] I ask to clarify, because I don't assume to know... if you intend to imply."},
    {"id": "p14_chilly",     "speaker": "pip", "text": "[playfully shivering, casual] Brrrr... it's getting chilly."},
    {"id": "p15_full",       "speaker": "kit", "text": "[warm, playful, polite] Just to clarify... did you intend to imply it's time to go inside?"},
    {"id": "p15_yes",        "speaker": "pip", "text": "[warm, smiling, amused] This time? Yes!"},
    {"id": "p15_know",       "speaker": "kit", "text": "[warm, quiet satisfaction] Now I know."},
]

STREAMS = {
    "narrator": NARRATOR_TURNS,
    "dialogue": DIALOGUE_TURNS,
}


def run_whisper_align(wav_path: str, out_dir: str) -> None:
    use_modal = (
        os.environ.get("HARNESS_WHISPER_BACKEND", "modal").lower() != "local"
        and MODAL_WHISPER
        and os.path.exists(MODAL_WHISPER)
    )
    if use_modal:
        cmd = [
            MODAL_WHISPER, wav_path,
            "--language", "en",
            "--word-timestamps", "True",
            "--condition-on-previous-text", "False",
            "--temperature", "0",
            "--output-dir", out_dir,
            "--output-format", "json",
        ]
    else:
        cmd = [
            MLX_WHISPER, wav_path,
            "--model", "mlx-community/whisper-base.en-mlx",
            "--language", "en",
            "--word-timestamps", "True",
            "--condition-on-previous-text", "False",
            "--temperature", "0",
            "--output-dir", out_dir,
            "--output-format", "json",
        ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def record_stream(name: str, turns: list[dict], key: str) -> dict:
    inputs = [{"voice_id": CAST[t["speaker"]]["voice_id"], "text": t["text"]} for t in turns]
    payload = {"model_id": MODEL_ID, "inputs": inputs}
    req = urllib.request.Request(
        "https://api.elevenlabs.io/v1/text-to-dialogue/with-timestamps?output_format=mp3_44100_192",
        data=json.dumps(payload).encode(),
        headers={"xi-api-key": key, "Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=180) as r:
        req_id = r.headers.get("request-id", "")
        res = json.loads(r.read())

    b64 = res.get("audio_base64") or res.get("audio_base_64")
    mp3_bytes = base64.b64decode(b64)
    mp3_path = os.path.join(TAKES_DIR, f"{name}.mp3")
    wav_path = os.path.join(TAKES_DIR, f"{name}.wav")
    with open(mp3_path, "wb") as f:
        f.write(mp3_bytes)

    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error", "-i", mp3_path,
            "-af", "aresample=48000:resampler=soxr:precision=28",
            "-ac", "1", "-c:a", "pcm_f32le", wav_path,
        ],
        check=True,
    )

    run_whisper_align(wav_path, TAKES_DIR)

    with open(os.path.join(TAKES_DIR, f"{name}.json")) as f:
        wdata = json.load(f)
    words = [w for seg in wdata.get("segments", []) for w in seg.get("words", [])]
    transcript = " ".join(seg["text"].strip() for seg in wdata.get("segments", []))

    vsegs = res.get("voice_segments", [])
    dur = float(vsegs[-1]["end_time_seconds"]) if vsegs else (float(words[-1]["end"]) if words else 0.0)
    turn_map = [
        {
            "index": int(seg["dialogue_input_index"]),
            "id": turns[int(seg["dialogue_input_index"])]["id"],
            "speaker": turns[int(seg["dialogue_input_index"])]["speaker"],
            "voice_id": seg["voice_id"],
            "text": turns[int(seg["dialogue_input_index"])]["text"],
            "start": round(float(seg["start_time_seconds"]), 4),
            "end": round(float(seg["end_time_seconds"]), 4),
        }
        for seg in vsegs
    ]

    meta = {
        "name": name,
        "request_id": req_id,
        "model_id": MODEL_ID,
        "cast": CAST,
        "chars": sum(len(t["text"]) for t in turns),
        "mp3_bytes": len(mp3_bytes),
        "duration": round(dur, 3),
        "word_count": len(words),
        "turns": turn_map,
        "whisper_text": transcript,
    }
    with open(os.path.join(TAKES_DIR, f"{name}.meta.json"), "w") as f:
        json.dump(meta, f, indent=2)
    print(f"[{name}] req={req_id}  dur={dur:.2f}s  words={len(words)}  turns={len(turn_map)}/{len(turns)}")
    print(f"  WHISPER: {transcript}")
    return meta


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stream", choices=["narrator", "dialogue", "all"], default="all")
    ap.add_argument("--takes", type=int, default=3)
    args = ap.parse_args()

    key = os.environ["ELEVENLABS_API_KEY"]
    keys = ["narrator", "dialogue"] if args.stream == "all" else [args.stream]
    for s in keys:
        for t in range(1, args.takes + 1):
            record_stream(f"{s}_t{t}", STREAMS[s], key)


if __name__ == "__main__":
    main()
