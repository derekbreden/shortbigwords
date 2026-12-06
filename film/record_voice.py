#!/usr/bin/env python3
"""
Multi-voice ElevenLabs eleven_v4 (/v1/text-to-dialogue/with-timestamps) studio
recording harness for "Short Big Words: It's Getting Dark".

Cast:
  - narrator : Roger - Calm, Clear and Neutral      (1L0ubPimgT4w6tFx3EmH)
  - pip      : Emma - Adorable and Upbeat           (pPdl9cQBQq4p6mRkZy2Z)
  - kit      : Teddy Twinkle - Cute Cartoon         (XjGYkUkzth8BPs29fmcV)

Every act begins with a throwaway warm-up turn (discarded on slice) so no
canonical line ever hits an eleven_v4 cold-start drop.

Usage:
  lockbox run -e elevenlabs -- ~/.local/share/harness/video-venv/bin/python \
      film/record_voice.py --act all --takes 3
  lockbox run -e elevenlabs -- ~/.local/share/harness/video-venv/bin/python \
      film/record_voice.py --pickup-json film/out/audio/takes/pickup_spec.json --takes 3
"""
import argparse
import base64
import json
import os
import subprocess
import urllib.request

MODEL_ID = "eleven_v4"
CAST = {
    "narrator": {
        "name": "Roger - Calm, Clear and Neutral",
        "voice_id": "1L0ubPimgT4w6tFx3EmH",
    },
    "pip": {
        "name": "Emma - Adorable and Upbeat",
        "voice_id": "pPdl9cQBQq4p6mRkZy2Z",
    },
    "kit": {
        "name": "Teddy Twinkle - Cute Cartoon",
        "voice_id": "XjGYkUkzth8BPs29fmcV",
    },
}

ROOT = os.path.dirname(os.path.abspath(__file__))
TAKES_DIR = os.path.join(ROOT, "out", "audio", "takes_cast")
os.makedirs(TAKES_DIR, exist_ok=True)
MLX_WHISPER = os.path.expanduser("~/.local/share/harness/video-venv/bin/mlx_whisper")


# Ordered turn specs per act. Turns with id starting with "_warmup" provide
# conversational context & vocal warm-up and are discarded during clock build.
ACTS = {
    "1": [
        {"id": "_warmup_act1",   "speaker": "narrator", "text": "[warm, conversational] Let's read a story together."},
        {"id": "p01_title",      "speaker": "narrator", "text": "[warm, conversational] It's Getting Dark."},
        {"id": "p01_author",     "speaker": "narrator", "text": "[warm, conversational] By Derek Bredensteiner."},
        {"id": "p01_dedication", "speaker": "narrator", "text": "[quiet, warm smile] For Elliott, who asks good questions."},
        {"id": "p02_outloud",    "speaker": "narrator", "text": "[warm, conversational] Some things we say out loud, like..."},
        {"id": "p02_catch",      "speaker": "pip",      "text": "[bright, playful] Catch!"},
        {"id": "p02_inside",     "speaker": "narrator", "text": "[warm, conversational] Some things stay inside our heads."},
        {"id": "p02_likethis",   "speaker": "narrator", "text": "[warm, playful] Like this..."},
        {"id": "p02_badoink",    "speaker": "narrator", "text": "[hushed, tiny playful whisper] b'doink... b'doink... b'doink."},
        {"id": "p03_dark",       "speaker": "pip",      "text": "[warm, observant] It's getting dark."},
        {"id": "p03_q_pip",      "speaker": "narrator", "text": "[warm, curious] And what's he thinking about there?"},
        {"id": "p03_a_sunset",   "speaker": "narrator", "text": "[warm, conversational] It's a sunset."},
        {"id": "p03_q_kit",      "speaker": "narrator", "text": "[warm, curious] And what's this guy thinking about?"},
        {"id": "p03_a_house",    "speaker": "narrator", "text": "[quiet smile] Ah, that's a house."},
        {"id": "p04_his_house",  "speaker": "narrator", "text": "[warm, conversational] Maybe it's his house."},
        {"id": "p04_q_doing",    "speaker": "narrator", "text": "[warm, curious] What's he doing?"},
        {"id": "p04_walking",    "speaker": "narrator", "text": "[warm, observant] He's walking away."},
        {"id": "p04_wait",       "speaker": "kit",      "text": "[earnest, curious] Wait."},
        {"id": "p04_whysay",     "speaker": "kit",      "text": "[earnest, curious] Why did you say that?"},
    ],
    "2": [
        {"id": "_warmup_act2",   "speaker": "kit",      "text": "[earnest, curious] Wait. Why did you say that?"},
        {"id": "p05_whyask",     "speaker": "pip",      "text": "[bright, curious] Why do you ask?"},
        {"id": "p05_clarify",    "speaker": "kit",      "text": "[warm, steady] To clarify."},
        {"id": "p05_whyclar",    "speaker": "pip",      "text": "[bright, curious] Why clarify?"},
        {"id": "p05_assume",     "speaker": "kit",      "text": "[warm, steady] I don't assume to know."},
        {"id": "p06_whatdont",   "speaker": "pip",      "text": "[bright, puzzled] What don't you know?"},
        {"id": "p06_intend",     "speaker": "kit",      "text": "[warm, steady] What you intend."},
        {"id": "p06_whatdo",     "speaker": "pip",      "text": "[puzzled, rising] What DO I intend?"},
        {"id": "p06_asking",     "speaker": "kit",      "text": "[sunny, warm deadpan] That's what I'm asking!"},
        {"id": "p07_help",       "speaker": "kit",      "text": "[warm, sincere] Help me clarify."},
        {"id": "p07_inside",     "speaker": "kit",      "text": "[warm, sincere] Did you intend to imply it's time to go inside?"},
        {"id": "p08_no",         "speaker": "pip",      "text": "[bright, reassuring] No! We don't have to go in yet."},
        {"id": "p08_pop",        "speaker": "narrator", "text": "[playful, tiny whisper] Pop!"},
        {"id": "p08_phew",       "speaker": "kit",      "text": "[soft, relieved] Phew..."},
        {"id": "p08_wait",       "speaker": "kit",      "text": "[curious] Wait."},
    ],
    "3": [
        {"id": "_warmup_act3a",  "speaker": "pip",      "text": "[bright, reassuring] No! We don't have to go in yet."},
        {"id": "_warmup_act3b",  "speaker": "kit",      "text": "[curious] Wait."},
        {"id": "p09_flash",      "speaker": "kit",      "text": "[warm, curious] Did you intend to imply we need a flashlight?"},
        {"id": "p10_no",         "speaker": "pip",      "text": "[bright, easy] No! I can still see it fine."},
        {"id": "p10_pop",        "speaker": "narrator", "text": "[playful, tiny whisper] Pop!"},
        {"id": "p10_anything",   "speaker": "kit",      "text": "[gentle curiosity] Wait... did you intend to imply anything... at all?"},
        {"id": "p11_no",         "speaker": "pip",      "text": "[warm chuckle, amused] No! I didn't intend to imply."},
        {"id": "p11_saw",        "speaker": "pip",      "text": "[warm, conversational] I just said what I saw."},
        {"id": "p11_ohlook",     "speaker": "pip",      "text": "[bright, hushed wonder] Oh, look!"},
        {"id": "p12_fireflies",  "speaker": "pip",      "text": "[open, delighted wonder] Fireflies!"},
        {"id": "p12_good_in",    "speaker": "pip",      "text": "[warm, smiling] Good thing you didn't go inside."},
        {"id": "p12_good_ass",   "speaker": "kit",      "text": "[warm, quiet] Good thing I didn't assume."},
    ],
    "4": [
        {"id": "_warmup_act4a",  "speaker": "pip",      "text": "[warm, smiling] Good thing you didn't go inside."},
        {"id": "_warmup_act4b",  "speaker": "kit",      "text": "[warm, quiet] Good thing I didn't assume."},
        {"id": "p13_whyask",     "speaker": "pip",      "text": "[bright, warm, curious] Why do you ask?"},
        {"id": "p13_seed_full",  "speaker": "kit",      "text": "[warm, clear, unhurried] I ask to clarify, because I don't assume to know... if you intend to imply."},
        {"id": "p14_chilly",     "speaker": "pip",      "text": "[playfully chilly] Brrrr... it's getting chilly."},
        {"id": "p15_full",       "speaker": "kit",      "text": "[warm, wryly amused] Just to clarify... did you intend to imply it's time to go inside?"},
        {"id": "p15_yes",        "speaker": "pip",      "text": "[bright, laughing] THIS time? Yes!"},
        {"id": "p15_know",       "speaker": "kit",      "text": "[warm, quiet satisfaction] Now I know."},
    ],
}


def alignment_to_words(alignment: dict, seg_char_start: int, seg_char_end: int) -> list[dict]:
    """Convert ElevenLabs character-level alignment slice into word timestamps."""
    chars = alignment.get("characters", [])
    starts = alignment.get("character_start_times_seconds", [])
    ends = alignment.get("character_end_times_seconds", [])
    words = []
    cur = []
    w_s = None
    w_e = None
    in_tag = False
    for idx in range(max(0, seg_char_start), min(len(chars), seg_char_end)):
        ch = chars[idx]
        if ch == "[":
            in_tag = True
            continue
        if ch == "]":
            in_tag = False
            continue
        if in_tag:
            continue
        if ch.isspace():
            if cur:
                words.append({"word": "".join(cur), "start": round(w_s, 4), "end": round(w_e, 4)})
                cur, w_s, w_e = [], None, None
        else:
            if w_s is None:
                w_s = float(starts[idx])
            w_e = float(ends[idx])
            cur.append(ch)
    if cur:
        words.append({"word": "".join(cur), "start": round(w_s, 4), "end": round(w_e, 4)})
    return words


def record_dialogue(name: str, turns: list[dict], key: str, run_whisper: bool = True) -> dict:
    inputs = [{"voice_id": CAST[t["speaker"]]["voice_id"], "text": t["text"]} for t in turns]
    payload = {"model_id": MODEL_ID, "inputs": inputs}
    req = urllib.request.Request(
        "https://api.elevenlabs.io/v1/text-to-dialogue/with-timestamps?output_format=mp3_44100_192",
        data=json.dumps(payload).encode(),
        headers={"xi-api-key": key, "Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=120) as r:
        req_id = r.headers.get("request-id", "")
        res = json.loads(r.read())

    b64 = res.get("audio_base64") or res.get("audio_base_64")
    mp3_bytes = base64.b64decode(b64)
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

    alignment = res.get("alignment") or res.get("normalized_alignment") or {}
    vsegs = res.get("voice_segments", [])
    turn_map = []
    for seg in vsegs:
        tidx = int(seg["dialogue_input_index"])
        turn = turns[tidx]
        words = alignment_to_words(alignment, seg["character_start_index"], seg["character_end_index"])
        turn_map.append({
            "index": tidx,
            "id": turn["id"],
            "speaker": turn["speaker"],
            "voice_id": seg["voice_id"],
            "text": turn["text"],
            "start": round(float(seg["start_time_seconds"]), 4),
            "end": round(float(seg["end_time_seconds"]), 4),
            "words": words,
        })

    whisper_text = ""
    if run_whisper and os.path.exists(MLX_WHISPER):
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
        with open(os.path.join(TAKES_DIR, f"{name}.json")) as f:
            wdata = json.load(f)
        whisper_text = " ".join(seg["text"].strip() for seg in wdata.get("segments", []))

    dur = float(turn_map[-1]["end"]) if turn_map else 0.0
    meta = {
        "name": name,
        "request_id": req_id,
        "model_id": MODEL_ID,
        "cast": CAST,
        "chars": sum(len(t["text"]) for t in turns),
        "mp3_bytes": len(mp3_bytes),
        "duration": round(dur, 3),
        "turns": turn_map,
        "whisper_text": whisper_text,
    }
    with open(os.path.join(TAKES_DIR, f"{name}.meta.json"), "w") as f:
        json.dump(meta, f, indent=2)
    print(f"[{name}] req={req_id}  dur={dur:.2f}s  turns={len(turn_map)}/{len(turns)}  | {whisper_text[:110]}")
    return meta


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--act", help="Act key 1..4 or 'all'")
    ap.add_argument("--pickup-json", help="Path to JSON with {'name': ..., 'turns': [...]}")
    ap.add_argument("--takes", type=int, default=3)
    ap.add_argument("--no-whisper", action="store_true")
    args = ap.parse_args()

    key = os.environ["ELEVENLABS_API_KEY"]
    if args.pickup_json:
        with open(args.pickup_json) as f:
            spec = json.load(f)
        for t in range(1, args.takes + 1):
            record_dialogue(f"pickup_{spec['name']}_t{t}", spec["turns"], key, run_whisper=not args.no_whisper)
    else:
        acts = ["1", "2", "3", "4"] if args.act == "all" else [args.act]
        for a in acts:
            for t in range(1, args.takes + 1):
                record_dialogue(f"act{a}_t{t}", ACTS[a], key, run_whisper=not args.no_whisper)


if __name__ == "__main__":
    main()
