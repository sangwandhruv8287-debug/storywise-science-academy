#!/usr/bin/env python3
"""Render bilingual 9:16 interactive HTML/CSS/SVG educational cards via Playwright + FFmpeg.

Chromium's HarfBuzz text shaper renders crisp Hindi Devanagari conjuncts and Latin
typography reliably in headless Linux without needing GPU hardware.
"""
import argparse
import html
import json
import subprocess
from pathlib import Path

from playwright.sync_api import sync_playwright

WIDTH = 1080
HEIGHT = 1920


def build_svg_icon(tag: str, accent: str) -> str:
    if tag == "jars":
        return f"""
        <svg viewBox="0 0 540 240" width="540" height="240">
          <g transform="translate(30,25)">
            <rect x="0" y="0" width="120" height="175" rx="20" fill="#10243A" stroke="#F4F7FB" stroke-width="5"/>
            <rect x="10" y="75" width="100" height="90" rx="12" fill="#9A7048" opacity="0.88"/>
            <circle cx="40" cy="115" r="7" fill="#5D3E21"/><circle cx="78" cy="135" r="9" fill="#5D3E21"/>
          </g>
          <g transform="translate(210,25)">
            <rect x="0" y="0" width="120" height="175" rx="20" fill="#10243A" stroke="#F4F7FB" stroke-width="5"/>
            <rect x="10" y="75" width="100" height="90" rx="12" fill="#55C8D8" opacity="0.78"/>
            <circle cx="45" cy="110" r="5" fill="#F4F7FB" opacity="0.8"/><circle cx="75" cy="140" r="5" fill="#F4F7FB" opacity="0.8"/>
          </g>
          <g transform="translate(390,25)">
            <rect x="0" y="0" width="120" height="175" rx="20" fill="#10243A" stroke="{accent}" stroke-width="5"/>
            <rect x="10" y="75" width="100" height="90" rx="12" fill="#F4F7FB" opacity="0.90"/>
          </g>
        </svg>"""
    if tag == "filter_mud":
        return """
        <svg viewBox="0 0 360 250" width="360" height="250">
          <polygon points="60,20 300,20 205,130 155,130" fill="#17324F" stroke="#F4F7FB" stroke-width="6"/>
          <circle cx="150" cy="65" r="11" fill="#9A7048"/><circle cx="195" cy="78" r="10" fill="#9A7048"/>
          <circle cx="176" cy="52" r="9" fill="#9A7048"/>
          <rect x="105" y="155" width="150" height="82" rx="16" fill="#10243A" stroke="#F4F7FB" stroke-width="5"/>
          <rect x="115" y="190" width="130" height="38" rx="8" fill="#55C8D8" opacity="0.75"/>
          <circle cx="180" cy="146" r="7" fill="#55C8D8"/>
        </svg>"""
    if tag == "evaporation":
        return """
        <svg viewBox="0 0 360 250" width="360" height="250">
          <path d="M55,135 Q180,225 305,135" fill="none" stroke="#F4F7FB" stroke-width="7"/>
          <path d="M80,145 Q180,200 280,145" fill="none" stroke="#55C8D8" stroke-width="14"/>
          <path d="M130,115 Q115,80 130,45" fill="none" stroke="#F4F7FB" stroke-width="5" opacity="0.75"/>
          <path d="M180,115 Q165,70 180,30" fill="none" stroke="#F4F7FB" stroke-width="5" opacity="0.85"/>
          <path d="M230,115 Q215,80 230,45" fill="none" stroke="#F4F7FB" stroke-width="5" opacity="0.75"/>
          <rect x="145" y="198" width="22" height="22" fill="#F4F7FB" stroke="#F5C451" stroke-width="3" transform="rotate(20 156 209)"/>
          <rect x="195" y="198" width="22" height="22" fill="#F4F7FB" stroke="#F5C451" stroke-width="3" transform="rotate(-15 206 209)"/>
        </svg>"""
    if tag == "tyndall":
        return """
        <svg viewBox="0 0 420 240" width="420" height="240">
          <rect x="120" y="30" width="180" height="180" rx="22" fill="#DCE7F3" fill-opacity="0.22" stroke="#F4F7FB" stroke-width="6"/>
          <polygon points="10,95 410,108 410,132 10,145" fill="#F5C451" fill-opacity="0.38" stroke="#F5C451" stroke-width="2"/>
          <circle cx="165" cy="118" r="7" fill="#F5C451"/><circle cx="205" cy="126" r="6" fill="#F5C451"/>
          <circle cx="248" cy="116" r="8" fill="#F5C451"/><circle cx="185" cy="134" r="5" fill="#F5C451"/>
        </svg>"""
    if tag == "quiz":
        return f"""
        <svg viewBox="0 0 240 240" width="220" height="220">
          <circle cx="120" cy="120" r="98" fill="#17324F" stroke="{accent}" stroke-width="10"/>
          <text x="120" y="156" text-anchor="middle" font-size="112" font-weight="800" fill="{accent}" font-family="Noto Sans, sans-serif">?</text>
        </svg>"""
    return f"""
    <svg viewBox="0 0 260 200" width="240" height="185">
      <rect x="20" y="25" width="220" height="150" rx="34" fill="#17324F" stroke="{accent}" stroke-width="8"/>
      <polyline points="75,102 115,140 190,65" fill="none" stroke="{accent}" stroke-width="14" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>"""


def render_html(tl: dict, sc: dict, idx: int, total: int) -> str:
    lang = tl.get("language", "en")
    font_family = "'Noto Sans Devanagari', 'Noto Sans', sans-serif" if lang == "hi" else "'Noto Sans', sans-serif"
    accent = sc.get("accent", "#F5C451")
    sp_color = sc.get("speaker_color", accent)
    pct = round(((idx + 1) / max(1, total)) * 100, 1)

    bullets_html = "".join(
        f'<div class="pill"><span class="dot" style="background:{accent}"></span>{html.escape(b)}</div>'
        for b in sc.get("bullets", [])[:3]
    )
    formula_html = (
        f'<div class="formula" style="border-color:{accent};color:{accent}">{html.escape(sc["formula"])}</div>'
        if sc.get("formula")
        else ""
    )
    icon_svg = build_svg_icon(sc.get("visual_tag", sc["kind"]), accent)

    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8"/>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: {WIDTH}px; height: {HEIGHT}px;
    background: radial-gradient(circle at 20% 18%, #1D3E5E 0%, #10243A 55%, #0A1828 100%);
    font-family: {font_family};
    color: #F4F7FB;
    padding: 180px 100px 450px 75px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    overflow: hidden;
  }}
  .top-bar {{ width: 100%; height: 12px; background: #234263; border-radius: 99px; overflow: hidden; margin-bottom: 24px; }}
  .top-fill {{ height: 100%; width: {pct}%; background: {accent}; border-radius: 99px; }}
  .badge {{
    display: inline-block; align-self: flex-start;
    padding: 12px 28px; border-radius: 999px;
    background: rgba(10,24,40,0.9); border: 3px solid {accent};
    color: {accent}; font-weight: 700; font-size: 30px; letter-spacing: 0.04em;
  }}
  .hero {{ text-align: center; margin-top: 20px; }}
  h1 {{ font-size: 74px; line-height: 1.16; font-weight: 800; color: #F4F7FB; margin-bottom: 18px; }}
  .sub {{ font-size: 36px; line-height: 1.35; color: #B8C7D9; }}
  .visual {{
    background: rgba(23,50,79,0.62); border: 3px solid rgba(255,255,255,0.14);
    border-radius: 36px; padding: 36px 24px; display: flex; justify-content: center; align-items: center;
    min-height: 330px; box-shadow: 0 22px 50px rgba(0,0,0,0.32);
  }}
  .formula {{
    text-align: center; font-size: 40px; font-weight: 700;
    padding: 20px 28px; border-radius: 22px; border: 3px solid {accent};
    background: rgba(10,24,40,0.88); margin-bottom: 20px;
  }}
  .pills {{ display: flex; flex-direction: column; gap: 18px; }}
  .pill {{
    display: flex; align-items: center; gap: 18px;
    font-size: 38px; font-weight: 600;
    background: rgba(23,50,79,0.92); border: 2px solid #2B4E73;
    border-radius: 22px; padding: 20px 28px;
  }}
  .dot {{ width: 18px; height: 18px; border-radius: 50%; flex-shrink: 0; }}
  .speaker-row {{ display: flex; justify-content: space-between; align-items: center; }}
  .speaker {{
    display: inline-flex; align-items: center; gap: 14px;
    padding: 14px 28px; border-radius: 999px;
    border: 3px solid {sp_color}; background: rgba(10,24,40,0.9);
    color: {sp_color}; font-size: 32px; font-weight: 700;
  }}
  .brand {{ font-size: 26px; color: #B8C7D9; font-weight: 600; }}
</style>
</head>
<body>
  <div>
    <div class="top-bar"><div class="top-fill"></div></div>
    <div class="badge">{html.escape(tl.get("badge", "STORYWISE SCIENCE"))}</div>
    <div class="hero">
      <h1>{html.escape(sc["headline"])}</h1>
      <div class="sub">{html.escape(sc.get("subtext", ""))}</div>
    </div>
  </div>
  <div class="visual">{icon_svg}</div>
  <div>
    {formula_html}
    <div class="pills">{bullets_html}</div>
  </div>
  <div class="speaker-row">
    <div class="speaker">● {html.escape(sc.get("speaker", "Dhruv"))}</div>
    <div class="brand">{html.escape(f"{idx+1}/{total}")}</div>
  </div>
</body>
</html>"""


def main() -> None:
    ap = argparse.ArgumentParser(description="Render interactive 9:16 HTML cards via Playwright to MP4")
    ap.add_argument("--timeline", required=True)
    ap.add_argument("--output", required=True)
    ap.add_argument("--fps", type=int, default=30)
    args = ap.parse_args()

    tl = json.loads(Path(args.timeline).read_text(encoding="utf-8"))
    out_mp4 = Path(args.output)
    slides_dir = out_mp4.parent / "playwright-slides"
    slides_dir.mkdir(parents=True, exist_ok=True)

    segments: list[Path] = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": WIDTH, "height": HEIGHT})
        for idx, sc in enumerate(tl["scenes"]):
            html_doc = render_html(tl, sc, idx, len(tl["scenes"]))
            png_path = slides_dir / f"scene-{sc['id']}.png"
            page.set_content(html_doc, wait_until="load")
            page.evaluate("() => document.fonts ? document.fonts.ready : Promise.resolve()")
            page.screenshot(path=str(png_path))

            dur = max(0.5, float(sc["duration_s"]))
            seg_mp4 = slides_dir / f"scene-{sc['id']}.mp4"
            frames = max(1, round(dur * args.fps))
            # Subtle Ken Burns zoom + clean fade-in per vertical card
            vf = (
                f"zoompan=z='min(zoom+0.0005,1.035)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
                f"d={frames}:s={WIDTH}x{HEIGHT}:fps={args.fps},"
                f"fade=t=in:st=0:d=0.25,format=yuv420p"
            )
            subprocess.run(
                [
                    "ffmpeg", "-y", "-loop", "1", "-i", str(png_path),
                    "-t", f"{dur:.3f}", "-vf", vf,
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "22",
                    "-r", str(args.fps), "-pix_fmt", "yuv420p", str(seg_mp4),
                ],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            segments.append(seg_mp4)
        browser.close()

    concat_list = slides_dir / "concat.txt"
    concat_list.write_text(
        "\n".join(f"file '{seg.resolve()}'" for seg in segments) + "\n",
        encoding="utf-8",
    )
    subprocess.run(
        ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_list), "-c", "copy", str(out_mp4)],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    print(f"Rendered Playwright vertical MP4: {out_mp4} ({len(segments)} scenes)")


if __name__ == "__main__":
    main()
