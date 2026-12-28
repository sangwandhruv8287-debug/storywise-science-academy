#!/usr/bin/env python3
"""FFprobe QA verifier for vertical 9:16 Storywise Reels."""
import argparse
import json
import subprocess
import sys
from pathlib import Path


def probe_json(video: Path) -> dict:
    cmd = [
        "ffprobe",
        "-v", "error",
        "-show_format",
        "-show_streams",
        "-of", "json",
        str(video),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return json.loads(res.stdout)


def main() -> None:
    ap = argparse.ArgumentParser(description="Verify vertical 9:16 MP4 meets Reels Studio specs")
    ap.add_argument("video", help="Path to rendered MP4")
    ap.add_argument("--report", help="Optional path to write JSON QA report")
    ap.add_argument("--width", type=int, default=1080)
    ap.add_argument("--height", type=int, default=1920)
    ap.add_argument("--min-duration", type=float, default=3.0)
    ap.add_argument("--max-duration", type=float, default=95.0)
    ap.add_argument("--require-subtitle-stream", action="store_true")
    args = ap.parse_args()

    video = Path(args.video)
    checks: list[dict] = []

    def check(name: str, ok: bool, detail: str) -> None:
        checks.append({"check": name, "ok": bool(ok), "detail": detail})

    if not video.is_file() or video.stat().st_size == 0:
        check("file_exists", False, f"Missing or empty: {video}")
        report = {"video": str(video), "passed": False, "checks": checks}
        if args.report:
            Path(args.report).write_text(json.dumps(report, indent=2), encoding="utf-8")
        print(json.dumps(report, indent=2))
        sys.exit(1)

    data = probe_json(video)
    streams = data.get("streams", [])
    fmt = data.get("format", {})
    vstream = next((s for s in streams if s.get("codec_type") == "video"), None)
    astream = next((s for s in streams if s.get("codec_type") == "audio"), None)
    sstream = next((s for s in streams if s.get("codec_type") == "subtitle"), None)

    duration = float(fmt.get("duration", 0.0))
    size_mb = video.stat().st_size / (1024 * 1024)

    check("file_size", size_mb > 0.05, f"{size_mb:.2f} MB")
    check("video_stream", vstream is not None, vstream.get("codec_name", "none") if vstream else "missing")
    if vstream:
        check(
            "resolution_9_16",
            int(vstream.get("width", 0)) == args.width and int(vstream.get("height", 0)) == args.height,
            f"{vstream.get('width')}x{vstream.get('height')} (expected {args.width}x{args.height})",
        )
        check("pix_fmt_yuv420p", vstream.get("pix_fmt") == "yuv420p", str(vstream.get("pix_fmt")))
        check("codec_h264", vstream.get("codec_name") == "h264", str(vstream.get("codec_name")))
    check("audio_stream", astream is not None, f"{astream.get('codec_name')} {astream.get('sample_rate')}Hz" if astream else "missing")
    check(
        "duration_range",
        args.min_duration <= duration <= args.max_duration,
        f"{duration:.2f}s (allowed {args.min_duration}-{args.max_duration}s)",
    )
    if args.require_subtitle_stream:
        check("subtitle_stream", sstream is not None, sstream.get("codec_name", "missing") if sstream else "missing")

    passed = all(c["ok"] for c in checks)
    report = {
        "video": str(video),
        "duration_s": round(duration, 2),
        "size_mb": round(size_mb, 2),
        "passed": passed,
        "checks": checks,
    }
    if args.report:
        rp = Path(args.report)
        rp.parent.mkdir(parents=True, exist_ok=True)
        rp.write_text(json.dumps(report, indent=2), encoding="utf-8")

    print(json.dumps(report, indent=2))
    if not passed:
        sys.exit(1)


if __name__ == "__main__":
    main()
