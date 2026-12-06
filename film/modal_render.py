#!/usr/bin/env python3
"""
Parallel cloud Chromium + FFmpeg renderer on Modal for
"Short Big Words: It's Getting Dark".

Fans out all 20 scenes across parallel Modal containers (4 vCPU / 4 GB RAM each),
encodes every segment directly to broadcast bt709 H.264 High@L4.1 with identical
30000 timescale, and stream-copies (`-c:v copy`) locally with mastered 48 kHz audio
in ~1 second — keeping heavy Chromium/x264 work completely off the local Mac.

Usage:
  ~/.local/share/hsm/modal-venv/bin/python film/modal_render.py deploy
  ~/.local/share/hsm/modal-venv/bin/python film/modal_render.py stills
  ~/.local/share/hsm/modal-venv/bin/python film/modal_render.py render [--fresh] [--shots s03_dark,s11_gate0]
"""
from __future__ import annotations

import argparse
import functools
import hashlib
import http.server
import io
import json
import os
import shutil
import socketserver
import subprocess
import sys
import tarfile
import tempfile
import threading
import time
from pathlib import Path
from typing import Any

import modal

APP_NAME = "sbw-render"
CLASS_NAME = "SceneRenderer"
VOLUME_NAME = "sbw-render-assets"
ENCODER_TAG = "modal_bt709_v1"
MAX_CONTAINERS = 20
SCALEDOWN_WINDOW_SECS = 180
LOCKBOX_BIN = Path.home() / ".local/bin/lockbox"

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
OUT = HERE / "out"
AUDIO = OUT / "audio"

app = modal.App(APP_NAME)
assets_vol = modal.Volume.from_name(VOLUME_NAME, create_if_missing=True)

render_image = (
    modal.Image.debian_slim(python_version="3.13")
    .apt_install("ffmpeg")
    .uv_pip_install("playwright")
    .run_commands("playwright install --with-deps chromium")
)


class _QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, fmt: str, *args: Any) -> None:
        return

    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


class _ThreadedServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def _collect_bundle_files() -> list[tuple[Path, str]]:
    """Return sorted (abs_path, arcname) pairs for every asset needed by stage.html."""
    entries: list[tuple[Path, str]] = []
    single_rels = [
        "film/stage.html",
        "film/stage.js",
        "film/firefly_centroids.json",
        "film/out/audio/timing.json",
    ]
    for rel in single_rels:
        p = REPO / rel
        if not p.is_file():
            raise FileNotFoundError(f"Missing render input: {p}")
        entries.append((p, rel))

    dir_rels = [
        "book-1/illustrations",
        "book-1/fonts",
        "film/out/layers",
    ]
    for drel in dir_rels:
        root = REPO / drel
        if not root.is_dir():
            raise FileNotFoundError(f"Missing asset directory: {root}")
        for p in sorted(root.iterdir()):
            if p.is_file() and not p.name.startswith("."):
                entries.append((p, f"{drel}/{p.name}"))
    return entries


def compute_bundle_signature(entries: list[tuple[Path, str]]) -> str:
    """Content SHA-256 across all stage code, timing, illustrations, fonts, and prepared layers."""
    h = hashlib.sha256()
    h.update(ENCODER_TAG.encode("utf-8"))
    for abs_path, arcname in entries:
        h.update(arcname.encode("utf-8"))
        h.update(b"\0")
        h.update(abs_path.read_bytes())
        h.update(b"\0")
    return h.hexdigest()[:16]


def ensure_bundle_uploaded(entries: list[tuple[Path, str]], sig: str) -> str:
    """Upload the ~16 MB stage+asset tarball once to Modal Volume if not already present."""
    vol = modal.Volume.from_name(VOLUME_NAME, create_if_missing=True)
    remote_rel = f"/bundles/{sig}.tar"
    try:
        existing = {e.path.lstrip("/") for e in vol.listdir("/bundles")}
    except Exception:
        existing = set()

    if f"bundles/{sig}.tar" in existing:
        print(f"[modal] bundle {sig} already cached on volume {VOLUME_NAME}", file=sys.stderr, flush=True)
        return remote_rel

    t0 = time.monotonic()
    with tempfile.NamedTemporaryFile(prefix=f"sbw-{sig}-", suffix=".tar", delete=False) as tf:
        tar_path = Path(tf.name)
    try:
        with tarfile.open(tar_path, "w") as tar:
            for abs_path, arcname in entries:
                tar.add(abs_path, arcname=arcname)
        size_mb = tar_path.stat().st_size / (1024 * 1024)
        print(
            f"[modal] uploading bundle {sig} ({len(entries)} files, {size_mb:.2f} MB) -> {VOLUME_NAME}...",
            file=sys.stderr,
            flush=True,
        )
        with vol.batch_upload(force=True) as batch:
            batch.put_file(str(tar_path), remote_rel)
        print(f"[modal] uploaded bundle {sig} in {time.monotonic() - t0:.2f}s", file=sys.stderr, flush=True)
    finally:
        try:
            tar_path.unlink()
        except OSError:
            pass
    return remote_rel


def write_atomic(dest: Path, data: bytes) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=f".{dest.name}.", dir=str(dest.parent))
    try:
        os.fchmod(fd, 0o644)
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
        os.replace(tmp_name, dest)
    except Exception:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


@app.cls(
    image=render_image,
    cpu=4.0,
    memory=4096,
    scaledown_window=SCALEDOWN_WINDOW_SECS,
    timeout=600,
    max_containers=MAX_CONTAINERS,
    volumes={"/assets": assets_vol},
)
class SceneRenderer:
    @modal.enter()
    def start_browser(self) -> None:
        from playwright.sync_api import sync_playwright

        self._pw = sync_playwright().start()
        self._browser = self._pw.chromium.launch(
            headless=True,
            args=[
                "--no-sandbox",
                "--disable-setuid-sandbox",
                "--disable-dev-shm-usage",
                "--force-color-profile=srgb",
                "--disable-background-timer-throttling",
                "--font-render-hinting=none",
            ],
        )
        self._servers: dict[str, tuple[_ThreadedServer, int]] = {}

    @modal.exit()
    def stop_browser(self) -> None:
        for srv, _ in self._servers.values():
            try:
                srv.shutdown()
                srv.server_close()
            except Exception:
                pass
        try:
            self._browser.close()
        except Exception:
            pass
        try:
            self._pw.stop()
        except Exception:
            pass

    def _ensure_served(self, sig: str) -> int:
        if sig in self._servers:
            return self._servers[sig][1]

        stage_dir = Path(f"/tmp/sbw_bundles/{sig}")
        ready_flag = stage_dir / ".ready"
        if not ready_flag.is_file():
            assets_vol.reload()
            tar_src = Path(f"/assets/bundles/{sig}.tar")
            if not tar_src.is_file():
                raise FileNotFoundError(f"Bundle not found on volume: {tar_src}")
            if stage_dir.exists():
                shutil.rmtree(stage_dir)
            stage_dir.mkdir(parents=True, exist_ok=True)
            with tarfile.open(tar_src, "r") as tar:
                tar.extractall(stage_dir)
            ready_flag.write_text("ok", encoding="utf-8")

        handler = functools.partial(_QuietHandler, directory=str(stage_dir))
        srv = _ThreadedServer(("127.0.0.1", 0), handler)
        port = srv.server_address[1]
        t = threading.Thread(target=srv.serve_forever, daemon=True)
        t.start()
        self._servers[sig] = (srv, port)
        return port

    def _open_stage(self, sig: str):
        port = self._ensure_served(sig)
        context = self._browser.new_context(
            viewport={"width": 1920, "height": 1080},
            device_scale_factor=1,
        )
        page = context.new_page()
        errors: list[str] = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        page.on("response", lambda r: errors.append(f"{r.status} {r.url}") if r.status >= 400 else None)
        page.goto(f"http://127.0.0.1:{port}/film/stage.html", wait_until="networkidle", timeout=90000)
        page.wait_for_function("window.filmReady === true || Boolean(window.filmError)", timeout=90000)
        ferr = page.evaluate("() => window.filmError || null")
        if ferr:
            context.close()
            raise RuntimeError(f"Stage init error: {ferr}")
        if errors:
            context.close()
            raise RuntimeError("Page errors:\n" + "\n".join(errors))
        return context, page, errors

    @modal.method()
    def render_segment(self, job: dict[str, Any]) -> dict[str, Any]:
        """Render one contiguous frame slice into a broadcast bt709 H.264 segment."""
        t0 = time.monotonic()
        sig = job["sig"]
        scene_id = job["id"]
        start_frame = int(job["start_frame"])
        end_frame = int(job["end_frame"])
        fps = int(job["fps"])
        count = end_frame - start_frame

        context, page, errors = self._open_stage(sig)
        try:
            with tempfile.TemporaryDirectory(prefix=f"sbw-{scene_id}-") as tmpdir:
                out_mp4 = Path(tmpdir) / f"{scene_id}.mp4"
                cmd = [
                    "ffmpeg", "-hide_banner", "-loglevel", "warning", "-y",
                    "-f", "image2pipe", "-framerate", str(fps), "-vcodec", "mjpeg", "-i", "pipe:0",
                    "-an",
                    "-vf", "scale=in_range=full:out_range=limited:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "16",
                    "-profile:v", "high", "-level:v", "4.1",
                    "-video_track_timescale", "30000",
                    "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                    "-bsf:v", "h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1",
                    "-movflags", "+faststart",
                    str(out_mp4),
                ]
                proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
                assert proc.stdin is not None
                for f in range(start_frame, end_frame):
                    page.evaluate("(fr) => window.renderFrame(fr)", f)
                    if errors:
                        proc.kill()
                        raise RuntimeError("Stage errors:\n" + "\n".join(errors))
                    jpg = page.screenshot(type="jpeg", quality=96)
                    proc.stdin.write(jpg)
                proc.stdin.close()
                stderr_out = proc.stderr.read().decode("utf-8", errors="replace") if proc.stderr else ""
                rc = proc.wait()
                if rc != 0:
                    raise RuntimeError(f"ffmpeg failed for {scene_id} (rc={rc}):\n{stderr_out}")
                mp4_bytes = out_mp4.read_bytes()
        finally:
            context.close()

        elapsed = time.monotonic() - t0
        return {
            "id": scene_id,
            "start_frame": start_frame,
            "end_frame": end_frame,
            "frame_count": count,
            "render_seconds": round(elapsed, 2),
            "fps_effective": round(count / max(elapsed, 0.01), 1),
            "mp4": mp4_bytes,
        }

    @modal.method()
    def render_stills(self, sig: str, shots: list[dict[str, Any]]) -> dict[str, Any]:
        """Capture keyframe verification stills + margin check telemetry + 1280x720 thumbnail."""
        t0 = time.monotonic()
        context, page, errors = self._open_stage(sig)
        results: list[dict[str, Any]] = []
        thumb_bytes: bytes | None = None
        try:
            for shot in shots:
                frame = int(shot["frame"])
                state = page.evaluate("(fr) => window.renderFrame(fr, { checkMargins: true })", frame)
                if errors:
                    raise RuntimeError("Stage errors:\n" + "\n".join(errors))
                jpg = page.screenshot(type="jpeg", quality=94)
                results.append({
                    "label": shot["label"],
                    "t_sec": shot["t_sec"],
                    "frame": frame,
                    "cam": state["cam"],
                    "marginWarnings": state["marginWarnings"],
                    "jpg": jpg,
                })

            # Render crisp 1920x1080 cover hero frame and Lanczos downscale to 1280x720 thumbnail
            page.evaluate("() => window.renderFrame(Math.round(2.4 * 30))")
            thumb_1920 = page.screenshot(type="jpeg", quality=96)
            with tempfile.TemporaryDirectory(prefix="sbw-thumb-") as td:
                in_p = Path(td) / "in.jpg"
                out_p = Path(td) / "out.jpg"
                in_p.write_bytes(thumb_1920)
                subprocess.run(
                    [
                        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
                        "-i", str(in_p), "-vf", "scale=1280:720:flags=lanczos", "-q:v", "2", str(out_p),
                    ],
                    check=True,
                )
                thumb_bytes = out_p.read_bytes()
        finally:
            context.close()

        return {
            "stills": results,
            "thumbnail_jpg": thumb_bytes,
            "render_seconds": round(time.monotonic() - t0, 2),
        }


def ensure_modal_auth_env() -> dict[str, str]:
    """Populate MODAL_TOKEN_ID and MODAL_TOKEN_SECRET from env or lockbox without printing values."""
    env = dict(os.environ)
    if not env.get("MODAL_TOKEN_ID") and LOCKBOX_BIN.is_file():
        res = subprocess.run([str(LOCKBOX_BIN), "get", "modal-token-id"], capture_output=True, text=True)
        if res.returncode == 0 and res.stdout.strip():
            env["MODAL_TOKEN_ID"] = res.stdout.strip()
    if not env.get("MODAL_TOKEN_SECRET") and LOCKBOX_BIN.is_file():
        res = subprocess.run([str(LOCKBOX_BIN), "get", "modal"], capture_output=True, text=True)
        if res.returncode == 0 and res.stdout.strip():
            env["MODAL_TOKEN_SECRET"] = res.stdout.strip()
    if not env.get("MODAL_TOKEN_ID") or not env.get("MODAL_TOKEN_SECRET"):
        raise RuntimeError(
            "Modal credentials missing; set MODAL_TOKEN_ID/MODAL_TOKEN_SECRET or store "
            "'modal-token-id' and 'modal' in lockbox"
        )
    os.environ["MODAL_TOKEN_ID"] = env["MODAL_TOKEN_ID"]
    os.environ["MODAL_TOKEN_SECRET"] = env["MODAL_TOKEN_SECRET"]
    return env


def _build_stills_shots(clock: dict[str, Any]) -> list[dict[str, Any]]:
    P = clock["phrases"]
    Hc = clock["hero_cues"]
    S = {s["id"]: s for s in clock["scenes"]}
    fps = int(clock["fps"])
    total_frames = int(clock["frames"])
    raw = [
        ("00_cover",          2.4),
        ("01a_halftitle",     S["s01a_halftitle"]["start"] + 1.4),
        ("01b_title",         P["p01_dedication"]["start"] + 0.6),
        ("02a_catch",         P["p02_catch"]["start"] + 0.45),
        ("02b_badoink",       Hc["badoink_beats"][2] + 0.25),
        ("03a_sunset",        P["p03_a_sunset"]["start"] + 0.4),
        ("03b_house",         P["p03_a_house"]["start"] + 0.4),
        ("04a_walk_left",     P["p04_walking"]["start"] + 0.4),
        ("04b_wait_right",    P["p04_whysay"]["start"] + 0.5),
        ("05_clarify_all",    P["p05_assume"]["start"] + 0.5),
        ("06_loop_arrow",     P["p06_asking"]["start"] + 0.75),
        ("07_inside_ask",     P["p07_inside"]["start"] + 0.5),
        ("08a_prepop_cloud",  P["p08_no"]["start"] + 0.6),
        ("08b_pop_phew_wait", P["p08_wait"]["start"] + 0.4),
        ("09a_grass_silence", S["s09_grass"]["start"] + 1.0),
        ("09b_flashlight",    P["p09_flash"]["start"] + 0.7),
        ("10a_prepop",        P["p10_no"]["start"] + 0.5),
        ("10a_pop_burst",     Hc["sp10_pop_sfx"] + 0.35),
        ("10b_closeup_open",  P["p10_anything"]["start"] + 0.8),
        ("10b_closeup_blink", S["s10b_closeup"]["start"] + 0.36),
        ("11a_sunset_no_ff",  P["p11_saw"]["start"] + 0.4),
        ("11b_first_firefly", P["p11_ohlook"]["start"] + 0.85),
        ("12_fireflies_all",  P["p12_good_ass"]["start"] + 0.7),
        ("13_seed_5words",    P["p13_seed_rest"]["end"] + 0.45),
        ("14a_chilly_shiver", P["p14_chilly"]["start"] + 0.35),
        ("14b_klassen_blink", Hc["sp14_kit_blink"]),
        ("15_merged_home",    P["p15_know"]["start"] + 0.8),
        ("16a_colophon",      S["s16a_colophon"]["start"] + 2.0),
        ("16b_backcover",     S["s16b_backcover"]["start"] + 3.8),
    ]
    out = []
    for label, t_sec in raw:
        frame = min(total_frames - 1, max(0, round(t_sec * fps)))
        out.append({"label": label, "t_sec": round(t_sec, 3), "frame": frame})
    return out


def run_stills() -> None:
    ensure_modal_auth_env()
    t_total = time.monotonic()
    clock = json.loads((AUDIO / "timing.json").read_text(encoding="utf-8"))
    entries = _collect_bundle_files()
    sig = compute_bundle_signature(entries)
    ensure_bundle_uploaded(entries, sig)

    shots = _build_stills_shots(clock)
    renderer = modal.Cls.from_name(APP_NAME, CLASS_NAME)()
    print(f"[modal] capturing {len(shots)} verification stills + thumbnail on {APP_NAME}...", file=sys.stderr, flush=True)
    res = renderer.render_stills.remote(sig, shots)

    review_dir = OUT / "review"
    review_dir.mkdir(parents=True, exist_ok=True)
    warn_count = 0
    for item in res["stills"]:
        write_atomic(review_dir / f"{item['label']}.jpg", item["jpg"])
        cam = item["cam"]
        warns = item["marginWarnings"]
        warn_count += len(warns)
        warn_str = f"  MARGIN_WARN={json.dumps(warns)}" if warns else ""
        print(
            f"Still {item['label']:<20} t={item['t_sec']:6.2f}s  "
            f"cam=({cam['cx']:.1f},{cam['cy']:.1f},{cam['scale']:.3f}){warn_str}",
            flush=True,
        )
    if res.get("thumbnail_jpg"):
        write_atomic(OUT / "thumbnail.jpg", res["thumbnail_jpg"])
    wall = time.monotonic() - t_total
    print(
        f"\n[modal] Captured {len(shots)} stills + thumbnail.jpg in {res['render_seconds']:.1f}s cloud "
        f"({wall:.1f}s wall)! Total margin warnings: {warn_count}",
        flush=True,
    )


def run_render(shots_filter: list[str], fresh: bool) -> None:
    ensure_modal_auth_env()
    t_total = time.monotonic()
    clock = json.loads((AUDIO / "timing.json").read_text(encoding="utf-8"))
    fps = int(clock["fps"])
    total_frames = int(clock["frames"])
    entries = _collect_bundle_files()
    sig = compute_bundle_signature(entries)

    seg_dir = OUT / "segments"
    seg_dir.mkdir(parents=True, exist_ok=True)

    jobs: list[dict[str, Any]] = []
    seg_files: list[Path] = []
    scenes = clock["scenes"]
    for i, s in enumerate(scenes):
        start_frame = round(s["start"] * fps)
        end_frame = round(scenes[i + 1]["start"] * fps) if i + 1 < len(scenes) else total_frames
        mp4 = seg_dir / f"{s['id']}.mp4"
        meta = seg_dir / f"{s['id']}.mp4.json"
        seg_files.append(mp4)
        if shots_filter and s["id"] not in shots_filter:
            continue
        prior = None
        if meta.is_file():
            try:
                prior = json.loads(meta.read_text(encoding="utf-8"))
            except Exception:
                prior = None
        if (
            not fresh
            and mp4.is_file()
            and prior
            and prior.get("sig") == sig
            and prior.get("encoder") == ENCODER_TAG
            and prior.get("startFrame") == start_frame
            and prior.get("endFrame") == end_frame
        ):
            print(f"[modal] Reuse {s['id']}: {end_frame - start_frame} frames", flush=True)
            continue
        jobs.append({
            "sig": sig,
            "id": s["id"],
            "start_frame": start_frame,
            "end_frame": end_frame,
            "fps": fps,
        })

    if jobs:
        ensure_bundle_uploaded(entries, sig)
        total_job_frames = sum(j["end_frame"] - j["start_frame"] for j in jobs)
        print(
            f"[modal] fanning out {len(jobs)} scene(s) ({total_job_frames} frames) in parallel "
            f"across up to {min(len(jobs), MAX_CONTAINERS)} Modal containers...",
            file=sys.stderr,
            flush=True,
        )
        renderer = modal.Cls.from_name(APP_NAME, CLASS_NAME)()
        t_cloud = time.monotonic()
        results = list(renderer.render_segment.map(jobs))
        for res in results:
            sid = res["id"]
            mp4 = seg_dir / f"{sid}.mp4"
            meta = seg_dir / f"{sid}.mp4.json"
            write_atomic(mp4, res["mp4"])
            write_atomic(
                meta,
                (json.dumps({
                    "sig": sig,
                    "encoder": ENCODER_TAG,
                    "startFrame": res["start_frame"],
                    "endFrame": res["end_frame"],
                }, indent=2) + "\n").encode("utf-8"),
            )
            mb = len(res["mp4"]) / (1024 * 1024)
            print(
                f"[modal] {sid:<16} {res['frame_count']:>4}f  {res['render_seconds']:5.1f}s "
                f"({res['fps_effective']:4.1f} fps, {mb:.2f} MB)",
                flush=True,
            )
        cloud_wall = time.monotonic() - t_cloud
        agg_fps = total_job_frames / max(cloud_wall, 0.01)
        print(
            f"[modal] All {len(jobs)} cloud segments complete in {cloud_wall:.1f}s wall "
            f"({agg_fps:.1f} aggregate fps across parallel containers)",
            flush=True,
        )

    if all(p.is_file() for p in seg_files):
        t_mux = time.monotonic()
        concat_txt = OUT / "concat.txt"
        lines = []
        for p in seg_files:
            escaped = str(p).replace("'", "'\\''")
            lines.append(f"file '{escaped}'")
        concat_txt.write_text("\n".join(lines) + "\n", encoding="utf-8")

        master_mp4 = OUT / "short-big-words-its-getting-dark.mp4"
        tmp_mp4 = OUT / ".short-big-words-its-getting-dark.mp4.tmp.mp4"
        subprocess.run(
            [
                "ffmpeg", "-hide_banner", "-loglevel", "warning", "-y",
                "-f", "concat", "-safe", "0", "-i", str(concat_txt),
                "-i", str(AUDIO / "mix-master.wav"),
                "-map", "0:v:0", "-map", "1:a:0",
                "-c:v", "copy",
                "-c:a", "aac", "-b:a", "320k", "-ar", "48000",
                "-metadata:s:a:0", "language=eng",
                "-metadata", "title=Short Big Words: It's Getting Dark",
                "-metadata", "artist=Derek Bredensteiner",
                "-movflags", "+faststart",
                str(tmp_mp4),
            ],
            check=True,
        )
        os.chmod(tmp_mp4, 0o644)
        os.replace(tmp_mp4, master_mp4)
        for ext in ("srt", "vtt"):
            src = AUDIO / f"film.{ext}"
            if src.is_file():
                shutil.copy2(src, OUT / f"short-big-words-its-getting-dark.{ext}")
        mux_sec = time.monotonic() - t_mux
        size_mb = master_mp4.stat().st_size / (1024 * 1024)
        total_wall = time.monotonic() - t_total
        print(
            f"\nMASTER FILM READY (stream-copy mux {mux_sec:.2f}s, total {total_wall:.1f}s): "
            f"{master_mp4} ({size_mb:.2f} MB)",
            flush=True,
        )


def run_deploy() -> None:
    env = ensure_modal_auth_env()
    modal_cli = Path(sys.executable).with_name("modal")
    cmd = [str(modal_cli) if modal_cli.is_file() else "modal", "deploy", str(Path(__file__).resolve())]
    subprocess.run(cmd, env=env, check=True)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("deploy", help="Deploy or update the Modal sbw-render app.")
    sub.add_parser("stills", help="Capture 29 verification stills + thumbnail on Modal.")

    p_render = sub.add_parser("render", help="Render scenes in parallel on Modal and stream-copy mux locally.")
    p_render.add_argument("--fresh", action="store_true", help="Ignore cached scene segments and re-render all.")
    p_render.add_argument("--shots", default="", help="Comma-separated scene IDs to render.")

    args = parser.parse_args(argv)
    if args.command == "deploy":
        run_deploy()
    elif args.command == "stills":
        run_stills()
    else:
        shots_filter = [s.strip() for s in args.shots.split(",") if s.strip()]
        run_render(shots_filter, args.fresh)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
