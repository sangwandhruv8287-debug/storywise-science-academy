#!/usr/bin/env python3
"""Build scene-aligned, multi-speaker scratch narration and captions using eSpeak NG."""
import argparse,json,subprocess,wave
from pathlib import Path
def stamp(sec):
    ms=round(sec*1000); h,ms=divmod(ms,3600000); m,ms=divmod(ms,60000); s,ms=divmod(ms,1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"
def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--input",required=True); ap.add_argument("--output",required=True)
    args=ap.parse_args(); data=json.loads(Path(args.input).read_text(encoding="utf-8"))
    out=Path(args.output); out.mkdir(parents=True,exist_ok=True)
    profiles=data["speakers"]; scene_records=[]; captions=[]; cursor=0.0
    for scene in data["scenes"]:
        line_dir=out/f"scene-{scene['id']}-lines"; line_dir.mkdir(exist_ok=True)
        chunks=[]; local=0.0
        for li,(speaker,line) in enumerate(scene["lines"],1):
            p=profiles[speaker]; target=line_dir/f"{li:02d}-{speaker.lower().replace(' ','-')}.wav"
            subprocess.run(["espeak-ng","-v",p["voice"],"-s",str(p["speed"]),"-p",str(p["pitch"]),"-w",str(target),line],check=True)
            with wave.open(str(target),"rb") as w: params=w.getparams(); frames=w.readframes(w.getnframes())
            dur=len(frames)/(params.framerate*params.nchannels*params.sampwidth)
            captions.append(f"{len(captions)+1}\n{stamp(cursor+local)} --> {stamp(cursor+local+dur)}\n{speaker}: {line}\n")
            chunks.append((params,frames)); local+=dur+0.22
        first=chunks[0][0]; silence=b"\\x00"*(int(first.framerate*.22)*first.nchannels*first.sampwidth)
        combined=bytearray()
        for i,(p,frames) in enumerate(chunks):
            if (p.nchannels,p.sampwidth,p.framerate)!=(first.nchannels,first.sampwidth,first.framerate): raise RuntimeError("Inconsistent WAV formats")
            if i: combined.extend(silence)
            combined.extend(frames)
        actual=max(0,local-.22); target_seconds=max(float(data.get("target_scene_seconds",22)),actual+float(scene.get("pause",2)))
        missing=max(0,int(first.framerate*target_seconds)-len(combined)//(first.nchannels*first.sampwidth))
        padded=bytes(combined)+b"\\x00"*(missing*first.nchannels*first.sampwidth)
        with wave.open(str(out/f"scene-{scene['id']}.wav"),"wb") as w: w.setparams(first); w.writeframes(padded)
        scene_records.append((first,padded,target_seconds)); cursor+=target_seconds
    first=scene_records[0][0]
    with wave.open(str(out/"narration.wav"),"wb") as w:
        w.setparams(first); w.writeframes(b"".join(record[1] for record in scene_records))
    (out/"captions.srt").write_text("\n".join(captions),encoding="utf-8")
    (out/"voice-info.txt").write_text("Distinct eSpeak presets are scratch voices for timing only, not publication-ready voice acting.\n",encoding="utf-8")
    print(f"Built {len(scene_records)} scene tracks; total timeline {cursor:.1f}s")
if __name__=="__main__": main()
