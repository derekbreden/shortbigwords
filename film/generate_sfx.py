#!/usr/bin/env python3
"""Generate restrained organic storybook foley bank via ElevenLabs /v1/sound-generation."""
import json
import os
import subprocess
import urllib.request

ROOT = os.path.dirname(os.path.abspath(__file__))
SFX_DIR = os.path.join(ROOT, "out", "audio", "sfx")
os.makedirs(SFX_DIR, exist_ok=True)

CUES = [
    ("book_open", "Soft warm hardcover picture book gently opening on a quiet desk, thick matte paper, dry intimate foley, no background noise", 1.6, 0.45),
    ("page_turn_1", "Single gentle turn of a thick matte picture book page, soft paper whisper, close dry intimate recording", 1.2, 0.45),
    ("page_turn_2", "Slow tender turn of a heavy uncoated storybook page, quiet warm paper slide, intimate studio foley", 1.2, 0.45),
    ("page_turn_3", "Soft calm page turn of a children's hardcover book closing gently, warm paper rustle, dry recording", 1.4, 0.45),
    ("pop_1", "Single crisp gentle whimsical soap bubble pop, clean dry acoustic storybook foley, zero reverb", 0.8, 0.50),
    ("pop_2", "Single soft playful hollow bubble pop like finger popping out of cheek gently, clean dry acoustic foley", 0.8, 0.50),
    ("crickets_twilight", "Peaceful distant summer twilight meadow crickets at dusk, very gentle sparse nocturnal ambience, soft warm air, no birds, no traffic", 22.0, 0.45),
    ("breeze_chilly", "Single gentle brief cool evening breeze softly whispering through meadow grass then fading to complete silence, intimate natural foley", 3.2, 0.45),
]


def main():
    key = os.environ["ELEVENLABS_API_KEY"]
    for name, prompt, dur, inf in CUES:
        mp3_p = os.path.join(SFX_DIR, f"{name}.mp3")
        wav_p = os.path.join(SFX_DIR, f"{name}.wav")
        payload = {
            "text": prompt,
            "duration_seconds": dur,
            "prompt_influence": inf,
        }
        req = urllib.request.Request(
            "https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_192",
            data=json.dumps(payload).encode(),
            headers={"xi-api-key": key, "Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=60) as r:
            data = r.read()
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
        print(f"SFX [{name}] -> {len(data)} bytes")


if __name__ == "__main__":
    main()
