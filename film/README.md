# Short Big Words: *It's Getting Dark* — Living-Stills Film Pipeline

Reproducible 1080p living-stills narrated picture-book film pipeline translating Derek's read-aloud pacing, warm parent-to-child asides, and visual pointing gestures into a 30 fps Weston Woods–inspired adaptation of Book 1.

- **YouTube Channel:** [@shortbigwords](https://www.youtube.com/@shortbigwords) (`UCusdxKUUBk616ylo7UF5w6w`)
- **Book 1 Film:** [Short Big Words: It's Getting Dark (Book 1 — Animated Picture Book)](https://youtu.be/3zezsMhZOpg)

## Architecture

| Stage | Script | Output (gitignored under `film/out/`) |
|---|---|---|
| 1. Layer & Plate Prep | `prep_layers.py` | Separated RGBA icon layers (13 ball dashes, house smoke/glow, horizon-cropped sinking sun, solid-lens flashlight + beam), non-mirrored organic 16:9 extensions, firefly-removed `sp11`, and connected-component cutouts + 4×-AA cel blink sprites (`film/out/layers/`). |
| 2. Whole-Script Single-Take Recording | `record_voice.py` | 3-voice ElevenLabs `eleven_v4` (`/v1/text-to-dialogue/with-timestamps`) cast following the age ladder (`Narrator > Older-Kid Blue > Younger-Kid Red`) — Roger (`1L0ubPimgT4w6tFx3EmH`, Narrator), Teddy Twinkle (`XjGYkUkzth8BPs29fmcV`, older-kid Blue / Pip), and Emma (`pPdl9cQBQq4p6mRkZy2Z`, younger-kid Red / Kit) — recorded as two unbroken whole-script takes (`narrator_t1` for all 16 Narrator lines, `dialogue_t2` for all 34 Pip+Kit lines; zero isolated pickups, warm-up opener trimmed on slice; `mp3_44100_192` → `soxr` 48 kHz float WAV + Modal GPU `modal-whisper` word JSON). |
| 3. Audio-First Clock | `build_voice_clock.py` | Zero-time-stretch (`1.000x`) monotonic Whisper + dual-threshold RMS-valley sliced voice stems with final-plosive release protection and a hard `<= -48 dBFS` hot-cut assertion (`voice_narrator/pip/kit.wav`, per-speaker loudness calibration, bounded micro-leveling), per-phrase `vis_start` sync, `timing.json`, `.srt`, and `.vtt`. |
| 3b. Voice Consistency Audit | `audit_voice_consistency.py` | Per-character back-to-back ear reels (`reel_narrator/pip/kit.mp3`), 3-tier age/pitch ladder gate (`F0(narrator) < F0(pip) < F0(kit)`), single-take provenance check (fails any cross-session splice), room-acoustics spectral-tilt check, automated acoustic outlier gate, and CMN speaker-embedding cosine similarity / zero-bleed separation check. |
| 4. Foley & Score | `generate_sfx.py`, `generate_music.py` | Organic book-turn / bubble-pop / breeze foley (`/v1/sound-generation`) + harmonically unified D-major 72 BPM felt-piano, nylon-guitar, pizzicato & celesta score (`/v1/music`). |
| 5. Mastering | `master_audio.py` | Per-role broadcast EQ/de-ess (warm baritone polish for Roger; natural ~10-yr boy clarity for Pip; silky warmth + crisp big-word articulation for Kit), shared `-27.5 dB` early-reflection studio room, `-53 dBFS` continuous room tone, peak-aligned page turns & pops, `40–7300 Hz` score band-limit with lookahead ducking, constant-gain EBU R128 master (`-8 dB` peak limiter, then one gain to `-16.0 LUFS` under a `-2.0 dBTP` ceiling; zero dynamic AGC pumping), and spectrogram telemetry (`audio_diagnostics.png`). |
| 6. Cloud 1080p Render & Mux | `modal_render.py` & `render.mjs` (`stage.html`, `stage.js`) | Parallel Modal cloud Playwright Chromium + FFmpeg (`sbw-render`, up to 20 containers @ 4 vCPU / 4 GB RAM) encoding `bt709` H.264 High@L4.1 `CRF 16` segments cached by SHA-256 → local 7s `-c:v copy` stream-copy mux with `AAC 320 kbps` master MP4 (`short-big-words-its-getting-dark.mp4`), sidecar `.srt`/`.vtt`, and `1280×720` thumbnail. |
| 7. YouTube Branding & Release Package | `youtube_package.py` | Deterministic `800×800` circular-safe Pip & Kit avatar, `2560×1440` TV/desktop/mobile safe-zone banner (`Literata` + `Lexend`), `1280×720` thumbnail, synced `.srt` captions, `metadata.json`/`metadata.txt` with auto-computed `>= 10s`-validated chapter timestamps from `timing.json`, and optional `--browser-mp4` `<50 MiB` `bt709` upload copy (`film/out/youtube/`). |

## One-Command Pipeline

`film/build_film.py` orchestrates all stages in order (`layers → clock → master → audit → render → youtube`), skipping paid ElevenLabs calls unless `--re-record` / `--regen-sfx` / `--regen-music` is passed, and gating render on `audit_voice_consistency.py`:

```bash
# Default deterministic rebuild (reuses locked takes, renders on Modal, builds YouTube package)
video-python film/build_film.py

# Run only selected stages or preview commands without running
video-python film/build_film.py --only audit,youtube
video-python film/build_film.py --from master --fresh --browser-mp4
video-python film/build_film.py --dry-run

# Re-record whole-script voice takes (never splice isolated pickups)
video-python film/build_film.py --re-record --takes 3
```

## Cloud Rendering on Modal (Default)

Rendering defaults to the deployed Modal app `sbw-render` in workspace `derekbreden`, authenticated via `lockbox` (`modal-token-id` + `modal`) using `modal-python` (`~/.local/bin/modal-python` / `~/.local/share/harness/modal-venv`; override with `SBW_MODAL_PYTHON`). All 20 scenes (`5,338` frames) fan out in parallel across 20 cloud containers (~3.5 min cloud wall-clock, ~6s local stream-copy mux, zero local Chrome/x264 RAM pressure).

```bash
# Deploy or update the Modal container app (only needed if modal_render.py changes)
modal-python film/modal_render.py deploy

# Capture 29 keyframe verification stills + margin check + 1280x720 thumbnail in the cloud
modal-python film/modal_render.py stills
# or: node film/render.mjs --stills

# Parallel cloud render of all 20 scenes (SHA-256 cached per scene) + local stream-copy mux
modal-python film/modal_render.py render [--fresh] [--shots s03_dark,s11_gate0]
# or: node film/render.mjs --render [--fresh]

# Local fallback (runs Chrome + FFmpeg on this Mac) or live interactive browser preview
node film/render.mjs --render --local --workers 3
node film/render.mjs --serve
```

## Individual Stage Commands

The four audio scripts (`record_voice.py`, `build_voice_clock.py`, `audit_voice_consistency.py`, `master_audio.py`) are built on `harness_audio`, the shared module behind the `audio-post` CLI in [derekbreden/harness](https://github.com/derekbreden/harness) (`craft/audio-post`). They reach it the way that CLI does: `video-python` with the module's `src` directory on `PYTHONPATH`. `build_film.py` sets that for every stage (override the location with `HARNESS_AUDIO_SRC`); run by hand, set it yourself:

```bash
export PYTHONPATH=~/Developer/harness/craft/audio-post/src

# 1. Prepare animation layers and 16:9 plates
video-python film/prep_layers.py

# 2. Record whole-script single takes via lockbox (never splice isolated pickups); --dry-run is free
video-python film/record_voice.py --stream all --takes 3 --dry-run
lockbox run -e elevenlabs -- video-python film/record_voice.py --stream all --takes 3
video-python film/audit_voice_consistency.py --mode takes

# 3. Assemble locked voice timeline, generate SFX/music, master, and run 50-line consistency audit
video-python film/build_voice_clock.py
lockbox run -e elevenlabs -- video-python film/generate_sfx.py
lockbox run -e elevenlabs -- video-python film/generate_music.py
video-python film/master_audio.py
video-python film/audit_voice_consistency.py --mode assembled --wav _v_pol.wav
audio-post verify film/out/audio/mix-master.wav -o film/out/audio/qa

# 4. Build YouTube avatar, banner, synced chapter metadata, captions, and optional <50 MiB upload MP4
video-python film/youtube_package.py [--browser-mp4] [--stage-tmp] [--clean-tmp]
```
