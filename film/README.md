# Short Big Words: *It's Getting Dark* — Living-Stills Film Pipeline

Reproducible 1080p living-stills narrated picture-book film pipeline translating Derek's read-aloud pacing, warm parent-to-child asides, and visual pointing gestures into a 30 fps Weston Woods–inspired adaptation of Book 1.

## Architecture

| Stage | Script | Output (gitignored under `film/out/`) |
|---|---|---|
| 1. Layer & Plate Prep | `prep_layers.py` | Separated RGBA icon layers (13 ball dashes, house smoke/glow, horizon-cropped sinking sun, solid-lens flashlight + beam), non-mirrored organic 16:9 extensions, firefly-removed `sp11`, and connected-component cutouts + 4×-AA cel blink sprites (`film/out/layers/`). |
| 2. Whole-Script Single-Take Recording | `record_voice.py` | 3-voice ElevenLabs `eleven_v4` (`/v1/text-to-dialogue/with-timestamps`) cast — Roger (`1L0ubPimgT4w6tFx3EmH`, Narrator), Emma (`pPdl9cQBQq4p6mRkZy2Z`, Pip), and Teddy Twinkle (`XjGYkUkzth8BPs29fmcV`, Kit) — recorded as two unbroken whole-script takes (`narrator_t1` for all 16 Narrator lines, `dialogue_t1` for all 34 Pip+Kit lines; zero isolated pickups, warm-up opener trimmed on slice; `mp3_44100_192` → `soxr` 48 kHz float WAV + Whisper word JSON). |
| 3. Audio-First Clock | `build_voice_clock.py` | Zero-time-stretch (`1.000x`) Whisper + dual-threshold RMS-valley sliced voice stems with a hard `<= -48 dBFS` hot-cut assertion (`voice_narrator/pip/kit.wav`, per-speaker loudness calibration, bounded micro-leveling), per-phrase `vis_start` sync, `timing.json`, `film.srt`, and `film.vtt`. |
| 3b. Voice Consistency Audit | `audit_voice_consistency.py` | Per-character back-to-back ear reels (`reel_narrator/pip/kit.mp3`), single-take provenance check (fails any cross-session splice), room-acoustics spectral-tilt check, automated acoustic outlier gate (active RMS, peak, F0, centroid, turn jumps), and speaker-embedding cosine similarity / zero-bleed separation check. |
| 4. Foley & Score | `generate_sfx.py`, `generate_music.py` | Organic book-turn / bubble-pop / breeze foley (`/v1/sound-generation`) + harmonically unified D-major 72 BPM felt-piano, nylon-guitar, pizzicato & celesta score (`/v1/music`). |
| 5. Mastering | `master_audio.py` | Per-role broadcast EQ/de-ess (warm baritone polish for Roger; gentle warmth + 3.2 kHz smoothing for Pip & Kit), shared `-27.5 dB` early-reflection studio room, `-53 dBFS` continuous room tone, peak-aligned page turns & pops, `40–7300 Hz` score band-limit with lookahead ducking, strictly linear constant-gain EBU R128 master (`-16.0 LUFS`, `<= -2.0 dBTP`, zero dynamic AGC pumping), and spectrogram telemetry (`audio_diagnostics.png`). |
| 6. Cloud 1080p Render & Mux | `modal_render.py` & `render.mjs` (`stage.html`, `stage.js`) | Parallel Modal cloud Playwright Chromium + FFmpeg (`sbw-render`, up to 20 containers @ 4 vCPU / 4 GB RAM) encoding `bt709` H.264 High@L4.1 `CRF 16` segments cached by SHA-256 → local 7s `-c:v copy` stream-copy mux with `AAC 320 kbps` master MP4 (`short-big-words-its-getting-dark.mp4`), sidecar `.srt`/`.vtt`, and `1280×720` thumbnail. |

## Cloud Rendering on Modal (Default)

Rendering defaults to the deployed Modal app `sbw-render` in workspace `derekbreden`, authenticated via `lockbox` (`modal-token-id` + `modal`) using `~/.local/share/hsm/modal-venv/bin/python` (override with `SBW_MODAL_PYTHON`). All 20 scenes (`5,338` frames) fan out in parallel across 20 cloud containers (~3.5 min cloud wall-clock, ~6s local stream-copy mux, zero local Chrome/x264 RAM pressure).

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
PY=~/.local/share/harness/video-venv/bin/python

# 1. Prepare animation layers and 16:9 plates
$PY film/prep_layers.py

# 2. Record whole-script single takes via lockbox (never splice isolated pickups)
lockbox run -e elevenlabs -- $PY film/record_voice.py --stream all --takes 3
$PY film/audit_voice_consistency.py --mode takes

# 3. Assemble locked voice timeline, generate SFX/music, master, and run 50-line consistency audit
$PY film/build_voice_clock.py
lockbox run -e elevenlabs -- $PY film/generate_sfx.py
lockbox run -e elevenlabs -- $PY film/generate_music.py
$PY film/master_audio.py
$PY film/audit_voice_consistency.py --mode assembled --wav _v_pol.wav
```
