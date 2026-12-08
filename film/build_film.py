#!/usr/bin/env python3
"""
One-command end-to-end pipeline runner for
"Short Big Words: It's Getting Dark" (living-stills 1080p film + YouTube package).

Default run (zero paid API calls — reuses locked voice/SFX/music takes):
  layers -> clock -> master -> audit -> render (Modal cloud) -> youtube

Optional flags:
  --only layers,clock,master,audit,render,youtube   Run a specific subset of stages
  --from master                                     Start at a specific stage
  --stills                                          Also capture 29 verification stills + thumbnail
  --re-record                                       Re-record whole-script voice takes via lockbox + ElevenLabs
  --takes N                                         Number of takes for --re-record (default: 3)
  --regen-sfx / --regen-music / --regen-audio       Regenerate SFX and/or music via lockbox + ElevenLabs
  --local                                           Render on this Mac instead of Modal cloud
  --fresh                                           Ignore cached scene segments during render
  --shots s03_dark,s11_gate0                        Render only selected shots
  --browser-mp4                                     Also produce <49.5 MiB bt709 upload copy
  --dry-run                                         Print planned commands without executing

Examples:
  video-python film/build_film.py
  video-python film/build_film.py --only audit,youtube
  video-python film/build_film.py --from master --fresh
  video-python film/build_film.py --re-record --takes 2 --only voice
"""
from __future__ import annotations

import argparse
import os
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
# The four audio scripts import harness_audio (derekbreden/harness, craft/audio-post) the way its
# audio-post CLI does: with the module's src directory on PYTHONPATH.
HARNESS_AUDIO_SRC = Path(os.environ.get("HARNESS_AUDIO_SRC", str(Path.home() / "Developer/harness/craft/audio-post/src")))

ALL_STAGES = [
    "layers",
    "voice",
    "clock",
    "sfx",
    "music",
    "master",
    "audit",
    "stills",
    "render",
    "youtube",
]

DEFAULT_STAGES = ["layers", "clock", "master", "audit", "render", "youtube"]


def resolve_video_python() -> str:
    env = os.environ.get("SBW_VIDEO_PYTHON")
    if env and Path(env).exists():
        return env
    for candidate in (
        shutil.which("video-python"),
        str(Path.home() / ".local/bin/video-python"),
        str(Path.home() / ".local/share/harness/video-venv/bin/python"),
        sys.executable,
    ):
        if candidate and Path(candidate).exists():
            return candidate
    return sys.executable


def resolve_modal_python() -> str:
    env = os.environ.get("SBW_MODAL_PYTHON")
    if env and Path(env).exists():
        return env
    for candidate in (
        shutil.which("modal-python"),
        str(Path.home() / ".local/bin/modal-python"),
        str(Path.home() / ".local/share/harness/modal-venv/bin/python"),
        str(Path.home() / ".local/share/hsm/modal-venv/bin/python"),
    ):
        if candidate and Path(candidate).exists():
            return candidate
    raise FileNotFoundError(
        "Could not locate modal-python (~/.local/bin/modal-python or ~/.local/share/harness/modal-venv/bin/python). "
        "Pass --local to render on this Mac or set SBW_MODAL_PYTHON."
    )


AUDIO_STAGES = {"voice", "audit-takes", "clock", "master", "audit"}


def stage_env(needs_audio: bool) -> dict[str, str]:
    """Environment for every stage: the shared audio module's src ahead of any existing PYTHONPATH."""
    if needs_audio and not (HARNESS_AUDIO_SRC / "harness_audio").is_dir():
        raise FileNotFoundError(
            f"harness_audio not found at {HARNESS_AUDIO_SRC}. Clone derekbreden/harness to ~/Developer/harness "
            "or set HARNESS_AUDIO_SRC to its craft/audio-post/src directory."
        )
    env = dict(os.environ)
    env["PYTHONPATH"] = os.pathsep.join(p for p in (str(HARNESS_AUDIO_SRC), env.get("PYTHONPATH", "")) if p)
    return env


def resolve_lockbox() -> str:
    found = shutil.which("lockbox") or str(Path.home() / ".local/bin/lockbox")
    if not Path(found).exists():
        raise FileNotFoundError(f"lockbox CLI not found at {found}")
    return found


def build_stage_commands(args: argparse.Namespace, stages: list[str]) -> list[tuple[str, list[str]]]:
    vpy = resolve_video_python()
    plan: list[tuple[str, list[str]]] = []

    for stage in stages:
        if stage == "layers":
            plan.append((stage, [vpy, str(HERE / "prep_layers.py")]))
        elif stage == "voice":
            lb = resolve_lockbox()
            plan.append((
                stage,
                [lb, "run", "-e", "elevenlabs", "--", vpy, str(HERE / "record_voice.py"),
                 "--stream", "all", "--takes", str(args.takes)],
            ))
            plan.append(("audit-takes", [vpy, str(HERE / "audit_voice_consistency.py"), "--mode", "takes"]))
        elif stage == "clock":
            plan.append((stage, [vpy, str(HERE / "build_voice_clock.py")]))
        elif stage == "sfx":
            lb = resolve_lockbox()
            plan.append((stage, [lb, "run", "-e", "elevenlabs", "--", vpy, str(HERE / "generate_sfx.py")]))
        elif stage == "music":
            lb = resolve_lockbox()
            plan.append((stage, [lb, "run", "-e", "elevenlabs", "--", vpy, str(HERE / "generate_music.py")]))
        elif stage == "master":
            plan.append((stage, [vpy, str(HERE / "master_audio.py")]))
        elif stage == "audit":
            plan.append((
                stage,
                [vpy, str(HERE / "audit_voice_consistency.py"), "--mode", "assembled", "--wav", "_v_pol.wav"],
            ))
        elif stage == "stills":
            if args.local:
                plan.append((stage, ["node", str(HERE / "render.mjs"), "--stills", "--local"]))
            else:
                mpy = resolve_modal_python()
                plan.append((stage, [mpy, str(HERE / "modal_render.py"), "stills"]))
        elif stage == "render":
            if args.local:
                cmd = ["node", str(HERE / "render.mjs"), "--render", "--local"]
            else:
                mpy = resolve_modal_python()
                cmd = [mpy, str(HERE / "modal_render.py"), "render"]
            if args.fresh:
                cmd.append("--fresh")
            if args.shots:
                cmd.extend(["--shots", args.shots])
            plan.append((stage, cmd))
        elif stage == "youtube":
            cmd = [vpy, str(HERE / "youtube_package.py")]
            if args.browser_mp4:
                cmd.append("--browser-mp4")
            plan.append((stage, cmd))
        else:
            raise ValueError(f"Unknown stage: {stage!r} (valid: {', '.join(ALL_STAGES)})")
    return plan


def main() -> int:
    ap = argparse.ArgumentParser(description="Run the Short Big Words Book 1 film & YouTube pipeline.")
    ap.add_argument("--only", help=f"Comma-separated stages to run ({','.join(ALL_STAGES)}).")
    ap.add_argument("--from", dest="from_stage", help="Run default stages starting from this stage.")
    ap.add_argument("--stills", action="store_true", help="Include keyframe stills + thumbnail capture.")
    ap.add_argument("--re-record", action="store_true", help="Include paid ElevenLabs whole-script voice recording.")
    ap.add_argument("--takes", type=int, default=3, help="Takes per stream for --re-record (default: 3).")
    ap.add_argument("--regen-sfx", action="store_true", help="Include paid ElevenLabs SFX generation.")
    ap.add_argument("--regen-music", action="store_true", help="Include paid ElevenLabs score generation.")
    ap.add_argument("--regen-audio", action="store_true", help="Shorthand for --re-record --regen-sfx --regen-music.")
    ap.add_argument("--local", action="store_true", help="Use local Chrome+FFmpeg instead of Modal cloud.")
    ap.add_argument("--fresh", action="store_true", help="Force re-render of all scene segments.")
    ap.add_argument("--shots", default="", help="Comma-separated scene IDs to render.")
    ap.add_argument("--browser-mp4", action="store_true", help="Also encode <49.5 MiB upload MP4 in youtube stage.")
    ap.add_argument("--dry-run", action="store_true", help="Print commands without running them.")
    args = ap.parse_args()

    if args.regen_audio:
        args.re_record = True
        args.regen_sfx = True
        args.regen_music = True

    if args.only:
        stages = [s.strip() for s in args.only.split(",") if s.strip()]
    else:
        stages = list(DEFAULT_STAGES)
        if args.re_record:
            stages.insert(stages.index("clock"), "voice")
        if args.regen_sfx:
            stages.insert(stages.index("master"), "sfx")
        if args.regen_music:
            stages.insert(stages.index("master"), "music")
        if args.stills:
            stages.insert(stages.index("render"), "stills")
        if args.from_stage:
            if args.from_stage not in stages:
                if args.from_stage in ALL_STAGES:
                    idx = ALL_STAGES.index(args.from_stage)
                    stages = [s for s in ALL_STAGES[idx:] if s in stages or s == args.from_stage]
                else:
                    raise SystemExit(f"Unknown --from stage: {args.from_stage!r}")
            else:
                stages = stages[stages.index(args.from_stage):]

    plan = build_stage_commands(args, stages)
    env = stage_env(needs_audio=not args.dry_run and any(label in AUDIO_STAGES for label, _ in plan))
    for label, cmd in plan:
        print(f"\n==> [{label}] {shlex.join(cmd)}", flush=True)
        if not args.dry_run:
            subprocess.run(cmd, cwd=REPO, check=True, env=env)

    print("\nPipeline complete.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
