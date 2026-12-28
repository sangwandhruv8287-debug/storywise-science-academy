#!/usr/bin/env python3
"""Generate mobile-safe styled ASS subtitles for 9:16 vertical Reels (EN + HI)."""
import argparse
import json
from pathlib import Path


def ass_time(seconds: float) -> str:
    cs = max(0, round(seconds * 100))
    h, cs = divmod(cs, 360_000)
    m, cs = divmod(cs, 6_000)
    s, cs = divmod(cs, 100)
    return f"{h}:{m:02}:{s:02}.{cs:02}"


def hex_to_ass_bgr(hex_color: str, alpha: str = "00") -> str:
    h = hex_color.lstrip("#")
    r, g, b = h[0:2], h[2:4], h[4:6]
    return f"&H{alpha}{b}{g}{r}".upper()


def wrap_caption(text: str, max_chars: int = 34) -> str:
    words = text.split()
    lines: list[str] = []
    cur: list[str] = []
    cur_len = 0
    for w in words:
        if cur and cur_len + 1 + len(w) > max_chars:
            lines.append(" ".join(cur))
            cur = [w]
            cur_len = len(w)
        else:
            cur.append(w)
            cur_len += len(w) + (1 if len(cur) > 1 else 0)
    if cur:
        lines.append(" ".join(cur))
    return r"\N".join(lines[:3])


def escape_ass_text(text: str) -> str:
    return text.replace("{", "(").replace("}", ")")


def main() -> None:
    ap = argparse.ArgumentParser(description="Build styled 1080x1920 ASS subtitles from timeline.json")
    ap.add_argument("--timeline", required=True)
    ap.add_argument("--output", required=True)
    ap.add_argument("--presets", default=str(Path(__file__).resolve().parents[1] / "config" / "presets.json"))
    args = ap.parse_args()

    tl = json.loads(Path(args.timeline).read_text(encoding="utf-8"))
    presets = json.loads(Path(args.presets).read_text(encoding="utf-8"))
    lang = tl["language"]
    font_cfg = presets["fonts"][lang]
    safe = presets["safe_zone_px"]
    vid = presets["video"]

    primary = hex_to_ass_bgr(presets["brand"]["white"], "00")
    outline = hex_to_ass_bgr(presets["brand"]["navy_dark"], "00")
    back_box = hex_to_ass_bgr(presets["brand"]["navy_dark"], "55")
    font_name = font_cfg["primary"]
    font_size = font_cfg["caption_size"] - 10  # crisp two-line mobile fit
    margin_v = max(240, safe["bottom"] - 80)
    margin_l = 80
    margin_r = 80

    header = f"""[Script Info]
Title: {tl['title']}
ScriptType: v4.00+
PlayResX: {vid['width']}
PlayResY: {vid['height']}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,{font_name},{font_size},{primary},{primary},{outline},{back_box},1,0,0,0,100,100,0,0,3,10,0,2,{margin_l},{margin_r},{margin_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events: list[str] = []
    for scene in tl["scenes"]:
        start = ass_time(scene["start_s"])
        end = ass_time(scene["start_s"] + scene["spoken_duration_s"])
        text = wrap_caption(escape_ass_text(scene["caption"]), max_chars=32 if lang == "en" else 28)
        events.append(f"Dialogue: 0,{start},{end},Default,{scene['speaker']},0,0,0,,{text}")

    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(header + "\n".join(events) + "\n", encoding="utf-8")
    print(f"Wrote styled ASS captions: {out} ({len(events)} events, font={font_name})")


if __name__ == "__main__":
    main()
