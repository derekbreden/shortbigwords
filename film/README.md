# Short Big Words: *It's Getting Dark* — Living-Stills Film Pipeline

Reproducible 1080p living-stills narrated picture-book film pipeline translating Derek's read-aloud pacing, warm parent-to-child asides, and visual pointing gestures into a 30 fps Weston Woods–inspired adaptation of Book 1.

## Architecture

| Stage | Script | Output (gitignored under `film/out/`) |
|---|---|---|
| 1. Layer & Plate Prep | `prep_layers.py` | Separated RGBA icon layers (13 ball dashes, house smoke/glow, horizon-cropped sinking sun, solid-lens flashlight + beam), non-mirrored organic 16:9 extensions, firefly-removed `sp11`, and connected-component cutouts + 4×-AA cel blink sprites (`film/out/layers/`). |
| 2. Voice Recording | `record_voice.py` | 4 sequentially chained ElevenLabs `eleven_v4` (`Roger`, `1L0ubPimgT4w6tFx3EmH`) chunks (`previous_request_ids`, `mp3_44100_192` → `soxr` 48 kHz float WAV + `mlx_whisper` word JSON). |
| 3. Audio-First Clock | `build_voice_clock.py` | Zero-time-stretch (`1.000x`) dual-threshold RMS-valley sliced voice stem, per-phrase `vis_start` spoken-onset sync, `timing.json`, `film.srt`, and `film.vtt`. |
| 4. Foley & Score | `generate_sfx.py`, `generate_music.py` | Organic book-turn / bubble-pop / breeze foley (`/v1/sound-generation`) + harmonically unified D-major 72 BPM felt-piano, nylon-guitar, pizzicato & celesta score (`/v1/music`). |
| 5. Mastering | `master_audio.py` | Broadcast vocal EQ/de-ess, shared `-27.5 dB` early-reflection studio room, `-53 dBFS` continuous room tone, peak-aligned page turns & pops, `40–7300 Hz` score band-limit with lookahead ducking, strictly linear constant-gain EBU R128 master (`-16.0 LUFS`, `-2.0 dBTP`, zero dynamic AGC pumping), and spectrogram telemetry (`audio_diagnostics.png`). |
| 6. Cloud 1080p Render & Mux | `modal_render.py` & `render.mjs` (`stage.html`, `stage.js`) | Parallel Modal cloud Playwright Chromium + FFmpeg (`sbw-render`, up to 20 containers @ 4 vCPU / 4 GB RAM) encoding `bt709` H.264 High@L4.1 `CRF 16` segments cached by SHA-256 → local 7s `-c:v copy` stream-copy mux with `AAC 320 kbps` master MP4 (`short-big-words-its-getting-dark.mp4`), sidecar `.srt`/`.vtt`, and `1280×720` thumbnail. |

## Cloud Rendering on Modal (Default)

Rendering defaults to the deployed Modal app `sbw-render` in workspace `derekbreden`, authenticated via `lockbox` (`modal-token-id` + `modal`) using `~/.local/share/hsm/modal-venv/bin/python` (override with `SBW_MODAL_PYTHON`). All 20 scenes (`5,116` frames) fan out in parallel across 20 cloud containers (~3 min cloud wall-clock, ~7s local stream-copy mux, zero local Chrome/x264 RAM pressure).

```bash
MODAL_PY=~/.local/share/hsm/modal-venv/bin/python

# Deploy or update the Modal container app (only needed if modal_render.py changes)
$MODAL_PY film/modal_render.py deploy

# Capture 29 keyframe verification stills + margin check + 1280x720 thumbnail in the cloud
$MODAL_PY film/modal_render.py stills
# or: node film/render.mjs --stills

# Parallel cloud render of all 20 scenes (SHA-256 cached per scene) + local stream-copy mux
$MODAL_PY film/modal_render.py render [--fresh] [--shots s03_dark,s11_gate0]
# or: node film/render.mjs --render [--fresh]

# Local fallback (runs Chrome + FFmpeg on this Mac) or live interactive browser preview
node film/render.mjs --render --local --workers 3
node film/render.mjs --serve
```

## Full Audio & Layer Rebuild

```bash
PY=/Users/derekbredensteiner/Developer/homesodamachine/tools/video-venv/bin/python3

# 1. Prepare animation layers and 16:9 plates
$PY film/prep_layers.py

# 2. Record narration chunks sequentially via lockbox (or reuse film/out/audio/takes/)
lockbox run -e elevenlabs -- $PY film/record_voice.py --chunk 1 --takes 3

# 3. Assemble locked voice timeline, generate SFX/music, and linearly master to -16.0 LUFS
$PY film/build_voice_clock.py
lockbox run -e elevenlabs -- $PY film/generate_sfx.py
lockbox run -e elevenlabs -- $PY film/generate_music.py
$PY film/master_audio.py
```
