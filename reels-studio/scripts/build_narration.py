#!/usr/bin/env python3
"""Build bilingual vertical Reel narration and exact scene timeline JSON.

Supports:
  - piper:  Free local CPU single-speaker neural TTS (default, matches repo)
  - mithi:  Multi-speaker neural TTS using Oomni/mithi-v2-flash
  - silent: Fast silent WAV stubs for CI layout/timing verification only
"""
import argparse
import json
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
import soundfile as sf


def format_srt_time(seconds: float) -> str:
    ms = max(0, round(seconds * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1_000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def normalize_to_mono_pcm(audio: np.ndarray) -> np.ndarray:
    arr = np.asarray(audio, dtype=np.float32)
    if arr.ndim > 1:
        arr = arr.mean(axis=1)
    peak = float(np.max(np.abs(arr))) if arr.size else 0.0
    if peak > 0.99:
        arr = arr * (0.95 / peak)
    return arr


def synthesize_piper(text: str, model: Path, out_wav: Path) -> tuple[np.ndarray, int]:
    subprocess.run(
        ["piper", "--model", str(model), "--output_file", str(out_wav)],
        input=text,
        text=True,
        check=True,
    )
    audio, sr = sf.read(str(out_wav), dtype="float32")
    return normalize_to_mono_pcm(audio), int(sr)


def estimate_silent_duration(text: str) -> float:
    words = max(4, len(text.split()))
    return round(max(2.5, min(9.0, words / 2.6)), 2)


def main() -> None:
    ap = argparse.ArgumentParser(description="Build bilingual narration + timeline.json for Reels Studio")
    ap.add_argument("--spec", required=True, help="Path to episode EN/HI JSON spec")
    ap.add_argument("--output", required=True, help="Output directory for WAVs, SRT, and timeline.json")
    ap.add_argument("--engine", choices=["piper", "mithi", "silent"], default="piper")
    ap.add_argument("--model", help="Path to Piper .onnx model (required for engine=piper)")
    ap.add_argument("--model-dir", help="Path to Mithi model directory (required for engine=mithi)")
    ap.add_argument("--presets", default=str(Path(__file__).resolve().parents[1] / "config" / "presets.json"))
    args = ap.parse_args()

    spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    presets = json.loads(Path(args.presets).read_text(encoding="utf-8"))
    lang = spec["language"]
    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)

    mithi_tts = None
    target_sr = 24000
    if args.engine == "piper":
        if not args.model:
            raise SystemExit("--model is required when --engine=piper")
        model_path = Path(args.model)
        if not model_path.is_file() or not Path(str(model_path) + ".json").is_file():
            raise SystemExit(f"Missing Piper model or .onnx.json sidecar: {model_path}")
    elif args.engine == "mithi":
        if not args.model_dir:
            raise SystemExit("--model-dir is required when --engine=mithi")
        import torch

        torch.set_num_threads(4)
        model_dir = Path(args.model_dir).resolve()
        sys.path.insert(0, str(model_dir))
        from run import Mithi  # type: ignore

        mithi_tts = Mithi(device="cpu")

    scene_audio_parts: list[np.ndarray] = []
    captions: list[str] = []
    timeline_scenes: list[dict] = []
    cursor = 0.0
    sample_rate = target_sr

    for idx, scene in enumerate(spec["scenes"], start=1):
        sid = scene["id"]
        speaker = scene["speaker"]
        narration_text = scene["narration"]
        caption_text = scene.get("caption", narration_text)
        pause_after = float(scene.get("pause_after_s", 0.4))
        scene_wav = out / f"scene-{sid}.wav"

        if args.engine == "piper":
            spoken_audio, sr = synthesize_piper(narration_text, Path(args.model), scene_wav)
            if idx == 1:
                sample_rate = sr
            elif sr != sample_rate:
                raise RuntimeError(f"Inconsistent sample rate from Piper: {sr} != {sample_rate}")
        elif args.engine == "mithi":
            voice = presets["speakers"].get(speaker, {}).get("mithi_voice", "satvik")
            raw = mithi_tts.synthesize(narration_text, lang=lang, voice=voice)
            spoken_audio = normalize_to_mono_pcm(raw)
            if not len(spoken_audio):
                raise RuntimeError(f"Mithi returned empty audio for scene {sid}")
            sr = 24000
            sample_rate = sr
        else:
            dur = estimate_silent_duration(narration_text)
            spoken_audio = np.zeros(int(dur * sample_rate), dtype=np.float32)

        pause_samples = np.zeros(int(round(pause_after * sample_rate)), dtype=np.float32)
        scene_track = np.concatenate([spoken_audio, pause_samples])
        sf.write(str(scene_wav), scene_track, sample_rate, subtype="PCM_16")

        spoken_dur = len(spoken_audio) / sample_rate
        total_dur = len(scene_track) / sample_rate
        start = cursor
        end = cursor + total_dur
        captions.append(
            f"{idx}\n{format_srt_time(start)} --> {format_srt_time(start + spoken_dur)}\n{caption_text}\n"
        )
        timeline_scenes.append(
            {
                "id": sid,
                "index": idx - 1,
                "kind": scene["kind"],
                "speaker": speaker,
                "speaker_color": presets["speakers"].get(speaker, {}).get("color", "#F5C451"),
                "headline": scene["headline"],
                "subtext": scene.get("subtext", ""),
                "caption": caption_text,
                "formula": scene.get("formula", ""),
                "bullets": scene.get("bullets", []),
                "visual_tag": scene.get("visual_tag", scene["kind"]),
                "accent": scene.get("accent", "#F5C451"),
                "start_s": round(start, 3),
                "spoken_duration_s": round(spoken_dur, 3),
                "duration_s": round(total_dur, 3),
                "end_s": round(end, 3),
                "wav": str(scene_wav),
            }
        )
        scene_audio_parts.append(scene_track)
        cursor = end

    full_audio = np.concatenate(scene_audio_parts)
    narration_wav = out / "narration.wav"
    sf.write(str(narration_wav), full_audio, sample_rate, subtype="PCM_16")
    captions_srt = out / "captions.srt"
    captions_srt.write_text("\n".join(captions), encoding="utf-8")

    timeline = {
        "episode_id": spec["episode_id"],
        "language": lang,
        "engine": args.engine,
        "series": spec.get("series", "Storywise Science Academy"),
        "class_level": spec.get("class_level", ""),
        "badge": spec.get("badge", ""),
        "title": spec["title"],
        "cta": spec["cta"],
        "sample_rate": sample_rate,
        "total_duration_s": round(cursor, 3),
        "narration_wav": str(narration_wav),
        "captions_srt": str(captions_srt),
        "quiz": spec.get("quiz", {}),
        "scenes": timeline_scenes,
    }
    timeline_path = out / "timeline.json"
    timeline_path.write_text(json.dumps(timeline, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Built narration ({args.engine}, {lang}): {len(timeline_scenes)} scenes, {cursor:.2f}s @ {sample_rate} Hz")


if __name__ == "__main__":
    main()
