#!/usr/bin/env python3
"""End-to-end vertical 9:16 Reel production orchestrator.

Pipeline:
  1. Narration + timeline.json (Piper / Mithi / silent dry-run)
  2. Styled ASS vertical captions (Devanagari/Latin safe zone)
  3. Video track rendering (manim / playwright / remotion)
  4. Optional Blender 3D transparent badge overlay
  5. FFmpeg mux (loudnorm -14 LUFS, H.264 yuv420p, +faststart, soft SRT + burned ASS)
  6. Cover PNG thumbnail + FFprobe QA verification report
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

STUDIO = Path(__file__).resolve().parents[1]


def run(cmd: list[str], env: dict | None = None, cwd: Path | None = None) -> None:
    print("+", " ".join(str(c) for c in cmd), flush=True)
    subprocess.run([str(c) for c in cmd], env=env, cwd=str(cwd) if cwd else None, check=True)


def escape_filter_path(path: Path) -> str:
    return str(path.resolve()).replace("\\", "/").replace(":", r"\:").replace("'", r"\'")


def main() -> None:
    ap = argparse.ArgumentParser(description="Render a complete bilingual 9:16 Storywise Reel")
    ap.add_argument("--episode", default="mixtures-reel-01")
    ap.add_argument("--lang", choices=["en", "hi"], required=True)
    ap.add_argument("--engine", choices=["manim", "playwright", "remotion"], default="manim")
    ap.add_argument("--tts", choices=["piper", "mithi", "silent"], default="piper")
    ap.add_argument("--piper-model", help="Path to Piper .onnx model")
    ap.add_argument("--mithi-model-dir", help="Path to Mithi model directory")
    ap.add_argument("--blender-overlay", help="Optional transparent PNG rendered by Blender 3D pipeline")
    ap.add_argument("--burn-captions", action="store_true", default=True)
    ap.add_argument("--no-burn-captions", dest="burn_captions", action="store_false")
    ap.add_argument("--output-dir", default=str(STUDIO / "build"))
    args = ap.parse_args()

    presets = json.loads((STUDIO / "config" / "presets.json").read_text(encoding="utf-8"))
    spec_path = STUDIO / "episodes" / args.episode / f"{args.lang}.json"
    if not spec_path.is_file():
        raise SystemExit(f"Episode spec not found: {spec_path}")

    work = Path(args.output_dir) / args.episode / f"{args.engine}-{args.lang}"
    work.mkdir(parents=True, exist_ok=True)
    narration_dir = work / "narration"

    # 1. Narration + timeline.json
    narr_cmd = [
        sys.executable,
        str(STUDIO / "scripts" / "build_narration.py"),
        "--spec", str(spec_path),
        "--output", str(narration_dir),
        "--engine", args.tts,
    ]
    if args.tts == "piper":
        model = args.piper_model
        if not model:
            default_name = presets["default_piper_models"][args.lang]
            candidate = Path.home() / ".cache" / "storywise-voices" / default_name
            if candidate.is_file():
                model = str(candidate)
            else:
                raise SystemExit(f"Piper model not found. Pass --piper-model or download {candidate}")
        narr_cmd += ["--model", model]
    elif args.tts == "mithi":
        if not args.mithi_model_dir:
            raise SystemExit("--mithi-model-dir required for --tts=mithi")
        narr_cmd += ["--model-dir", args.mithi_model_dir]
    run(narr_cmd)

    timeline_path = narration_dir / "timeline.json"
    narration_wav = narration_dir / "narration.wav"
    captions_srt = narration_dir / "captions.srt"

    # 2. Styled ASS captions
    captions_ass = narration_dir / "captions.ass"
    run([
        sys.executable,
        str(STUDIO / "scripts" / "build_subtitles.py"),
        "--timeline", str(timeline_path),
        "--output", str(captions_ass),
    ])

    # 3. Render raw vertical video
    raw_video = work / "raw-video.mp4"
    env = os.environ.copy()
    env["REEL_TIMELINE"] = str(timeline_path.resolve())

    if args.engine == "manim":
        manim_dir = work / "manim-media"
        run([
            "manim",
            "--fps", str(presets["video"]["fps"]),
            "--resolution", f"{presets['video']['width']},{presets['video']['height']}",
            "--media_dir", str(manim_dir),
            str(STUDIO / "templates" / "manim" / "reel_chemistry_template.py"),
            "VerticalChemistryReel",
        ], env=env)
        rendered = next(manim_dir.rglob("VerticalChemistryReel.mp4"), None)
        if not rendered:
            raise RuntimeError("Manim did not produce VerticalChemistryReel.mp4")
        shutil.copy2(rendered, raw_video)

    elif args.engine == "playwright":
        run([
            sys.executable,
            str(STUDIO / "templates" / "playwright" / "render_interactive_cards.py"),
            "--timeline", str(timeline_path),
            "--output", str(raw_video),
        ], env=env)

    elif args.engine == "remotion":
        remotion_dir = STUDIO / "templates" / "remotion"
        props_file = work / "remotion-props.json"
        props_file.write_text(
            json.dumps({"timeline": json.loads(timeline_path.read_text(encoding="utf-8"))}, ensure_ascii=False),
            encoding="utf-8",
        )
        rem_cmd = [
            "npx", "remotion", "render",
            "src/index.ts", "ScienceReelVertical",
            str(raw_video.resolve()),
            f"--props={props_file.resolve()}",
            "--codec=h264",
            "--pixel-format=yuv420p",
            "--concurrency=2",
        ]
        chrome = shutil.which("google-chrome") or shutil.which("chromium")
        if chrome:
            rem_cmd.append(f"--browser-executable={chrome}")
        run(rem_cmd, cwd=remotion_dir, env=env)

    # 4. FFmpeg mux: loudness norm, optional Blender overlay, burned-in ASS + soft SRT
    final_mp4 = work / f"storywise-{args.episode}-{args.engine}-{args.lang}.mp4"
    aud = presets["audio"]
    vid = presets["video"]
    loudnorm = f"loudnorm=I={aud['target_lufs']}:TP={aud['true_peak_db']}:LRA={aud['lra']}"

    vf_parts = [f"scale={vid['width']}:{vid['height']}:flags=lanczos", "setsar=1"]
    if args.burn_captions:
        vf_parts.append(f"ass='{escape_filter_path(captions_ass)}'")

    cmd = ["ffmpeg", "-y", "-i", str(raw_video), "-i", str(narration_wav), "-i", str(captions_srt)]
    if args.blender_overlay and Path(args.blender_overlay).is_file():
        cmd += ["-i", str(args.blender_overlay)]
        fc = (
            f"[0:v]{','.join(vf_parts)}[base];"
            f"[3:v]scale=150:-1[ov];"
            f"[base][ov]overlay=W-w-44:72[vout]"
        )
        cmd += ["-filter_complex", fc, "-map", "[vout]"]
    else:
        cmd += ["-vf", ",".join(vf_parts), "-map", "0:v:0"]

    cmd += [
        "-map", "1:a:0",
        "-map", "2:0",
        "-af", loudnorm,
        "-ar", str(aud["sample_rate"]),
        "-ac", str(aud["channels"]),
        "-c:v", vid["codec"],
        "-pix_fmt", vid["pix_fmt"],
        "-preset", vid["preset"],
        "-crf", str(vid["crf"]),
        "-r", str(vid["fps"]),
        "-c:a", aud["codec"],
        "-b:a", aud["bitrate"],
        "-c:s", "mov_text",
        "-metadata:s:s:0", f"language={'hin' if args.lang == 'hi' else 'eng'}",
        "-movflags", vid["movflags"],
        "-shortest",
        str(final_mp4),
    ]
    run(cmd)

    # 5. Cover thumbnail (1.5s into video)
    cover_png = work / f"cover-{args.episode}-{args.engine}-{args.lang}.png"
    run(["ffmpeg", "-y", "-ss", "1.5", "-i", str(final_mp4), "-frames:v", "1", str(cover_png)])

    # 6. QA verification
    qa_report = work / "qa-report.json"
    run([
        sys.executable,
        str(STUDIO / "scripts" / "qa_check.py"),
        str(final_mp4),
        "--report", str(qa_report),
        "--require-subtitle-stream",
    ])
    print(f"DONE: {final_mp4}")


if __name__ == "__main__":
    main()
