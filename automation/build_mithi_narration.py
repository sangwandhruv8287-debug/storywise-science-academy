#!/usr/bin/env python3
"""Build bilingual, multi-character narration with Mithi v2 Flash neural TTS."""
import argparse, json, sys
from pathlib import Path
import numpy as np
import soundfile as sf
import torch

def stamp(seconds):
    ms=round(seconds*1000); h,ms=divmod(ms,3600000); m,ms=divmod(ms,60000); s,ms=divmod(ms,1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--input",required=True); ap.add_argument("--output",required=True); ap.add_argument("--model-dir",required=True)
    args=ap.parse_args()
    torch.set_num_threads(4)
    model_dir=Path(args.model_dir).resolve()
    sys.path.insert(0,str(model_dir))
    from run import Mithi
    tts=Mithi(device="cpu")
    data=json.loads(Path(args.input).read_text(encoding="utf-8"))
    out=Path(args.output); out.mkdir(parents=True,exist_ok=True)
    sample_rate=24000; cursor=0.0; captions=[]; scene_tracks=[]
    for scene in data["scenes"]:
        pieces=[]; local=0.0
        line_dir=out/f"scene-{scene['id']}-lines"; line_dir.mkdir(exist_ok=True)
        for index,(speaker,line) in enumerate(scene["lines"],1):
            voice=data["speakers"][speaker]["mithi_voice"]
            audio=tts.synthesize(line,lang=data["language"],voice=voice)
            audio=np.asarray(audio,dtype=np.float32).reshape(-1)
            if not len(audio): raise RuntimeError(f"Empty audio for {speaker}: {line}")
            path=line_dir/f"{index:02d}-{speaker.lower().replace(' ','-')}.wav"
            sf.write(path,audio,sample_rate,subtype="PCM_16")
            duration=len(audio)/sample_rate
            captions.append(f"{len(captions)+1}\n{stamp(cursor+local)} --> {stamp(cursor+local+duration)}\n{speaker}: {line}\n")
            pieces.append(audio); local+=duration
            if index < len(scene["lines"]): pieces.append(np.zeros(int(sample_rate*.28),dtype=np.float32)); local+=.28
        spoken=local
        target=max(float(data.get("target_scene_seconds",22)),spoken+float(scene.get("pause",2)))
        pieces.append(np.zeros(int((target-spoken)*sample_rate),dtype=np.float32))
        track=np.concatenate(pieces)
        sf.write(out/f"scene-{scene['id']}.wav",track,sample_rate,subtype="PCM_16")
        scene_tracks.append(track); cursor+=target
    full=np.concatenate(scene_tracks)
    sf.write(out/"narration.wav",full,sample_rate,subtype="PCM_16")
    (out/"captions.srt").write_text("\n".join(captions),encoding="utf-8")
    (out/"voice-info.txt").write_text(
        "Neural narration generated with Mithi v2 Flash. Voices: Satvik (Dhruv), Charvi (Diya), "
        "Vaidehi (Professor Meera), Anirban (SciBot). CPU inference; 24 kHz mono. "
        "Please listen for Hindi/English scientific-term pronunciation before publication.\n",
        encoding="utf-8")
    print(f"Built {len(scene_tracks)} scenes, {len(captions)} dialogue lines, {cursor:.1f}s at 24 kHz.")

if __name__=="__main__": main()
