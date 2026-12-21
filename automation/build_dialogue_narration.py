#!/usr/bin/env python3
"""Build scene-aligned, multi-speaker scratch narration and captions using eSpeak NG.

Speaker voices are distinct eSpeak presets for timing and editing only. They are
not neural/actor-quality voice performances and are not approved for publication.
"""
import argparse,json,subprocess,wave
from pathlib import Path

def stamp(sec):
    ms=round(sec*1000); h,ms=divmod(ms,3600000); m,ms=divmod(ms,60000); s,ms=divmod(ms,1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--input",required=True); ap.add_argument("--output",required=True)
    args=ap.parse_args()
    data=json.loads(Path(args.input).read_text(encoding="utf-8"))
    out=Path(args.output); out.mkdir(parents=True,exist_ok=True)
    base=data["speakers"]; scene_records=[]; all_srt=[]; cursor=0.0
    for si,scene in enumerate(data["scenes"],1):
        scene_dir=out/f"scene-{scene['id']}-lines"; scene_dir.mkdir(exist_ok=True)
        chunks=[]; local=0.0
        for li,(speaker,line) in enumerate(scene["lines"],1):
            profile=base[speaker]; wav_path=scene_dir/f"{li:02d}-{speaker.lower().replace(' ','-')}.wav"
            cmd=["espeak-ng","-v",profile["voice"],"-s",str(profile["speed"]),"-p",str(profile["pitch"]),"-w",str(wav_path),line]
            subprocess.run(cmd,check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
            with wave.open(str(wav_path),"rb") as w:
                params=w.getparams(); frames=w.readframes(w.getnframes())
            duration=len(frames)/(params.framerate*params.nchannels*params.sampwidth)
            chunks.append((params,frames)); start=cursor+local
            all_srt.append(f"{len(all_srt)+1}\n{stamp(start)} --> {stamp(start+duration)}\n{speaker}: {line}\n")
            local+=duration+0.22
        first=chunks[0][0]; silence=b"\x00"*(int(first.framerate*.22)*first.nchannels*first.sampwidth)
        combined=bytearray()
        for i,(p,frames) in enumerate(chunks):
            if (p.nchannels,p.sampwidth,p.framerate)!=(first.nchannels,first.sampwidth,first.framerate):
                raise RuntimeError("Inconsistent WAV formats")
            if i: combined.extend(silence)
            combined.extend(frames)
        scene_wav=out/f"scene-{scene['id']}.wav"
        with wave.open(str(scene_wav),"wb") as w: w.setparams(first); w.writeframes(bytes(combined))
        actual=local-.22
        target=max(float(data.get("target_scene_seconds",20)),actual+float(scene.get("pause",2)))
        if target>actual:
            pad=b"\x00"*(int(first.framerate*(target-actual))*first.nchannels*first.sampwidth)
            with wave.open(str(scene_wav),"ab") as w: w.writeframes(pad)
        scene_records.append((first,combined,target))
        cursor+=target
    first=scene_records[0][0]; joined=bytearray()
    for p,frames,target in scene_records:
        joined.extend(frames)
        missing=max(0,int(first.framerate*target)-len(frames)//(first.nchannels*first.sampwidth))
        joined.extend(b"\x00"*(missing*first.nchannels*first.sampwidth))
    with wave.open(str(out/"narration.wav"),"wb") as w: w.setparams(first); w.writeframes(bytes(joined))
    (out/"captions.srt").write_text("\n".join(all_srt),encoding="utf-8")
    (out/"voice-info.txt").write_text("Multi-speaker eSpeak scratch voices; not final voice acting.\n",encoding="utf-8")
    print(f"Built {len(scene_records)} scene tracks; total timeline {cursor:.1f}s")
if __name__=="__main__": main()
