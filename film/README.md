# Short Big Words: *It's Getting Dark* — Living-Stills Film Pipeline

Reproducible 1080p living-stills narrated picture-book film pipeline translating Derek's read-aloud pacing, warm parent-to-child asides, and visual pointing gestures into a 30 fps Weston Woods–inspired adaptation of Book 1.

## Architecture

| Stage | Script | Output (gitignored under `film/out/`) |
|---|---|---|
| 1. Layer & Plate Prep | `prep_layers.py` | Separated RGBA icon layers (13 ball dashes, house smoke/glow, sinking sun, flashlight beam), seamless 16:9 square extensions, firefly-removed `sp11`, and Tier-1 cutouts/blinks (`film/out/layers/`). |
| 2. Voice Recording | `record_voice.py` | 4 sequentially chained ElevenLabs `eleven_v4` (`Roger`, `1L0ubPimgT4w6tFx3EmH`) chunks (`previous_request_ids`, `mp3_44100_192` → `soxr` 48 kHz float WAV + `mlx_whisper` word JSON). |
| 3. Audio-First Clock | `build_voice_clock.py` | Zero-time-stretch (`1.000x`) dual-threshold RMS-valley sliced voice stem, `timing.json`, `film.srt`, and `film.vtt`. |
| 4. Foley & Score | `generate_sfx.py`, `generate_music.py` | Organic book-turn / bubble-pop / breeze foley (`/v1/sound-generation`) + harmonically unified D-major 72 BPM felt-piano, nylon-guitar, pizzicato & celesta score (`/v1/music`). |
| 5. Mastering | `master_audio.py` | Broadcast vocal EQ/de-ess, shared `-27.5 dB` early-reflection studio room, `-53 dBFS` continuous room tone, `40–7300 Hz` score band-limit with smooth lookahead ducking, 2-pass linear EBU R128 master (`-16.0 LUFS`, `<= -1.8 dBTP`), and spectrogram telemetry card (`audio_diagnostics.png`). |
| 6. 1080p Render & Mux | `render.mjs` (`stage.html`, `stage.js`) | Deterministic headless Chrome + Puppeteer (`1920×1080` @ 30 fps) → FFmpeg `image2pipe` SHA-256 cached scene clips → `bt709` H.264 `CRF 16` + `AAC 320 kbps` master MP4 (`short-big-words-its-getting-dark.mp4`), sidecar `.srt`/`.vtt`, and `1280×720` thumbnail. |

## Rebuilding

```bash
PY=/Users/derekbredensteiner/Developer/homesodamachine/tools/video-venv/bin/python3

# 1. Prepare animation layers and 16:9 plates
$PY film/prep_layers.py

# 2. Record narration chunks sequentially via lockbox (or reuse film/out/audio/takes/)
lockbox run -e elevenlabs -- $PY film/record_voice.py --chunk 1 --takes 3
# ...chain winning request_ids into chunks 2, 3, 4

# 3. Assemble locked voice timeline, generate SFX/music, and master to -16.0 LUFS
$PY film/build_voice_clock.py
lockbox run -e elevenlabs -- $PY film/generate_sfx.py
lockbox run -e elevenlabs -- $PY film/generate_music.py
$PY film/master_audio.py

# 4. Verify 29 keyframes + zero margin warnings, then render full 1080p master
node film/render.mjs --stills
node film/render.mjs --render --workers 3
```
