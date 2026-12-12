#!/usr/bin/env python3
"""Generate keyless eSpeak NG narration previews and scene-aligned SRT captions.

The synthetic voices are timing/proof-of-pipeline assets, not approved final voice acting.
"""
import argparse, json, subprocess, wave
from pathlib import Path

def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--output", required=True)
    args=ap.parse_args()
    data=json.loads(Path(args.input).read_text(encoding="utf-8"))
    out=Path(args.output); out.mkdir(parents=True, exist_ok=True)
    voice=data["voice"]; speed=str(data.get("speed",145))
    wavs=[]; srt=[]; cursor=0.0
    for index, scene in enumerate(data["scenes"],1):
        wav_path=out/f"scene-{scene['id']}.wav"
        run(["espeak-ng","-v",voice,"-s",speed,"-w",str(wav_path),scene["text"]])
        with wave.open(str(wav_path),"rb") as w:
            params=w.getparams(); frames=w.readframes(w.getnframes())
        duration=len(frames)/(params.framerate*params.nchannels*params.sampwidth)
        start=cursor
        end=start+duration
        srt.append(f"{index}\n{stamp(start)} --> {stamp(end)}\n{scene['caption']}\n")
        wavs.append((params,frames))
        cursor=end+0.35
    # Join mono/stereo PCM segments with short silence; eSpeak emits matching WAV format.
    first=wavs[0][0]
    silence_frames=int(first.framerate*0.35)
    silence=b"\x00"*(silence_frames*first.nchannels*first.sampwidth)
    combined=bytearray()
    for i,(params,frames) in enumerate(wavs):
        if (params.nchannels,params.sampwidth,params.framerate)!=(first.nchannels,first.sampwidth,first.framerate):
            raise RuntimeError("Inconsistent eSpeak WAV format between scenes")
        if i: combined.extend(silence)
        combined.extend(frames)
    with wave.open(str(out/"narration.wav"),"wb") as w:
        w.setparams(first); w.writeframes(bytes(combined))
    (out/"captions.srt").write_text("\n".join(srt),encoding="utf-8")
    (out/"voice-info.txt").write_text(
        f"Language: {data['language']}\nVoice: {voice}\nSpeed: {speed}\n"
        f"Duration: {cursor:.1f} seconds\nSynthetic preview only; replace with reviewed voice acting for publication.\n",
        encoding="utf-8")
    print(f"Created {out/'narration.wav'} ({cursor:.1f}s) and captions.srt")

def stamp(seconds):
    ms=round(seconds*1000); h,ms=divmod(ms,3600000); m,ms=divmod(ms,60000); s,ms=divmod(ms,1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"

if __name__=="__main__":
    main()
