#!/usr/bin/env python3
"""
Sequential 4-chunk ElevenLabs eleven_v4 (Roger) studio recording harness for
"Short Big Words: It's Getting Dark".

Usage:
  lockbox run -e elevenlabs -- /Users/derekbredensteiner/Developer/homesodamachine/tools/video-venv/bin/python3 \
      film/record_voice.py --chunk 1 --takes 3
  lockbox run -e elevenlabs -- ... film/record_voice.py --chunk 2 --prev <req_id1> --takes 3
"""
import argparse
import json
import os
import subprocess
import urllib.request

ROGER_VOICE_ID = "1L0ubPimgT4w6tFx3EmH"
MODEL_ID = "eleven_v4"
ROOT = os.path.dirname(os.path.abspath(__file__))
TAKES_DIR = os.path.join(ROOT, "out", "audio", "takes")
os.makedirs(TAKES_DIR, exist_ok=True)
MLX_WHISPER = "/Users/derekbredensteiner/Developer/homesodamachine/tools/video-venv/bin/mlx_whisper"

CHUNKS = {
    "1": (
        "[warm, conversational] It's Getting Dark.\n\n"
        "By Derek Bredensteiner.\n\n"
        "[quiet, warm smile] For Elliott, who asks good questions.\n\n"
        "[warm, conversational] Some things we say out loud, like...\n\n"
        "[bright, playful] Catch!\n\n"
        "[warm, conversational] Some things stay inside our heads. Like this...\n\n"
        "[hushed, tiny playful whisper] b'doink... b'doink... b'doink.\n\n"
        "[warm, observant] It's getting dark.\n\n"
        "[warm, curious] And what's he thinking about there?\n\n"
        "It's a sunset.\n\n"
        "And what's this guy thinking about?\n\n"
        "[quiet smile] Ah, that's a house.\n\n"
        "Maybe it's his house.\n\n"
        "[warm, curious] What's he doing?\n\n"
        "He's walking away.\n\n"
        "[earnest, curious] Wait. Why did you say that?"
    ),
    "2": (
        "[light, curious] Why do you ask?\n\n"
        "[warm, steady] To clarify.\n\n"
        "[light, curious] Why clarify?\n\n"
        "[warm, steady] I don't assume to know.\n\n"
        "[light, puzzled] What don't you know?\n\n"
        "[warm, steady] What you intend.\n\n"
        "[puzzled, rising] What DO I intend?\n\n"
        "[sunny, warm deadpan] That's what I'm asking!\n\n"
        "[warm, sincere] Help me clarify.\n\n"
        "Did you intend to imply it's time to go inside?\n\n"
        "[bright, reassuring] No! We don't have to go in yet.\n\n"
        "[playful, tiny whisper] Pop!\n\n"
        "[soft, relieved] Phew...\n\n"
        "[curious] Wait."
    ),
    "3": (
        "[warm, curious] Did you intend to imply we need a flashlight?\n\n"
        "[bright, easy] No! I can still see it fine.\n\n"
        "[playful, tiny whisper] Pop!\n\n"
        "[quiet, gentle curiosity] Wait... did you intend to imply anything... at all?\n\n"
        "[warm chuckle, amused] No! I didn't intend to imply.\n\n"
        "[warm, conversational] I just said what I saw.\n\n"
        "[bright, hushed wonder] Oh, look!\n\n"
        "[open, delighted wonder] Fireflies!\n\n"
        "[warm, smiling] Good thing you didn't go inside.\n\n"
        "[warm, quiet] Good thing I didn't assume."
    ),
    "4": (
        "[soft, curious] Why do you ask?\n\n"
        "[warm, clear, unhurried] I ask to clarify, because I don't assume to know... if you intend to imply.\n\n"
        "[soft, playfully chilly] Brrrr... it's getting chilly.\n\n"
        "[warm, wryly amused] Just to clarify... did you intend to imply it's time to go inside?\n\n"
        "[bright, laughing] THIS time? Yes!\n\n"
        "[warm, quiet satisfaction] Now I know."
    ),
}


def record_one(name: str, text: str, prev_ids: list[str], key: str):
    payload = {"text": text, "model_id": MODEL_ID}
    if prev_ids:
        payload["previous_request_ids"] = prev_ids[-3:]
    req = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{ROGER_VOICE_ID}?output_format=mp3_44100_192",
        data=json.dumps(payload).encode(),
        headers={"xi-api-key": key, "Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        req_id = r.headers.get("request-id", "")
        mp3_bytes = r.read()

    mp3_path = os.path.join(TAKES_DIR, f"{name}.mp3")
    wav_path = os.path.join(TAKES_DIR, f"{name}.wav")
    with open(mp3_path, "wb") as f:
        f.write(mp3_bytes)

    # Decode ONCE via soxr precision=28 to 48kHz mono 32-bit float WAV
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error", "-i", mp3_path,
            "-af", "aresample=48000:resampler=soxr:precision=28",
            "-ac", "1", "-c:a", "pcm_f32le", wav_path,
        ],
        check=True,
    )

    # Run mlx_whisper (NO --initial-prompt!)
    subprocess.run(
        [
            MLX_WHISPER, wav_path,
            "--model", "mlx-community/whisper-base.en-mlx",
            "--language", "en",
            "--word-timestamps", "True",
            "--condition-on-previous-text", "False",
            "--temperature", "0",
            "--output-dir", TAKES_DIR,
            "--output-format", "json",
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    json_path = os.path.join(TAKES_DIR, f"{name}.json")
    with open(json_path) as f:
        wdata = json.load(f)
    words = [w for seg in wdata.get("segments", []) for w in seg.get("words", [])]
    dur = float(words[-1]["end"]) if words else 0.0
    transcript = " ".join(seg["text"].strip() for seg in wdata.get("segments", []))

    meta = {
        "name": name,
        "request_id": req_id,
        "prev_request_ids": prev_ids[-3:],
        "chars": len(text),
        "mp3_bytes": len(mp3_bytes),
        "word_count": len(words),
        "last_word_end": round(dur, 3),
        "whisper_text": transcript,
    }
    with open(os.path.join(TAKES_DIR, f"{name}.meta.json"), "w") as f:
        json.dump(meta, f, indent=2)
    print(f"[{name}] req={req_id}  dur={dur:.2f}s  words={len(words)}  | {transcript[:120]}")
    return meta


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--chunk", help="Chunk key 1..4")
    ap.add_argument("--pickup-name", help="Custom pickup name")
    ap.add_argument("--pickup-text", help="Custom pickup text")
    ap.add_argument("--takes", type=int, default=3)
    ap.add_argument("--prev", nargs="*", default=[], help="Chained previous_request_ids (oldest -> newest)")
    args = ap.parse_args()

    key = os.environ["ELEVENLABS_API_KEY"]
    if args.pickup_name and args.pickup_text:
        for t in range(1, args.takes + 1):
            record_one(f"pickup_{args.pickup_name}_t{t}", args.pickup_text, args.prev, key)
    else:
        text = CHUNKS[args.chunk]
        for t in range(1, args.takes + 1):
            record_one(f"chunk{args.chunk}_t{t}", text, args.prev, key)


if __name__ == "__main__":
    main()
