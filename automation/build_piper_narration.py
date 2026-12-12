#!/usr/bin/env python3
"""Build free local Piper TTS preview tracks and scene-aligned SRT captions.

This is a single-speaker language preview. It is not the final four-character
performance mix; character-separated dialogue is a later production stage.
"""
import argparse, json, subprocess, wave
from pathlib import Path

def run(cmd):
    subprocess.run(cmd, check=True)

def stamp(seconds):
    ms=round(seconds*1000); h,ms=divmod(ms,3600000); m,ms=divmod(ms,60000); s,ms=divmod(ms,1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--input",required=True)
    ap.add_argument("--output",required=True)
    ap.add_argument("--model",required=True,help="Path to a licensed Piper .onnx model")
    args=ap.parse_args()
    model=Path(args.model)
    if not model.is_file() or not Path(str(model)+".json").is_file():
        raise SystemExit("Piper model and matching .onnx.json config are required")
    data=json.loads(Path(args.input).read_text(encoding="utf-8"))
    out=Path(args.output); out.mkdir(parents=True,exist_ok=True)
    segments=[]; subtitles=[]; cursor=0.0
    for index,scene in enumerate(data["scenes"],1):
        wav_path=out/f"scene-{scene['id']}.wav"
        subprocess.run(["piper","--model",str(model),"--output_file",str(wav_path)],
                       input=scene["text"],text=True,check=True)
        with wave.open(str(wav_path),"rb") as w:
            params=w.getparams(); frames=w.readframes(w.getnframes())
        duration=len(frames)/(params.framerate*params.nchannels*params.sampwidth)
        subtitles.append(f"{index}\n{stamp(cursor)} --> {stamp(cursor+duration)}\n{scene['caption']}\n")
        segments.append((params,frames)); cursor += duration + 0.45
    first=segments[0][0]
    silence=b"\x00"*(int(first.framerate*0.45)*first.nchannels*first.sampwidth)
    combined=bytearray()
    for i,(params,frames) in enumerate(segments):
        if (params.nchannels,params.sampwidth,params.framerate)!=(first.nchannels,first.sampwidth,first.framerate):
            raise RuntimeError("Piper produced inconsistent WAV formats")
        if i: combined.extend(silence)
        combined.extend(frames)
    with wave.open(str(out/"narration.wav"),"wb") as w:
        w.setparams(first); w.writeframes(bytes(combined))
    (out/"captions.srt").write_text("\n".join(subtitles),encoding="utf-8")
    (out/"voice-info.txt").write_text(
        f"Engine: Piper TTS\nLanguage: {data['language']}\nModel: {model.name}\n"
        f"Duration: {cursor:.1f} seconds\n"
        "Single-speaker neural preview only. Not approved as final character acting. "
        "Check model-card licence before public or commercial distribution.\n",encoding="utf-8")
    print(f"Created Piper narration ({cursor:.1f}s)")

if __name__=="__main__":
    main()
