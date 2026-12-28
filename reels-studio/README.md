# Storywise Reels Studio (9:16 Cloud Production Pipeline)

Android-friendly, 100% cloud-based vertical video production workspace (**1080×1920 @ 30fps**) supporting **separate Hindi and English** educational Chemistry Reels — built with **free/open-source tools only** (zero paid APIs).

## Architecture
```text
reels-studio/
├── config/presets.json                 # 1080x1920, safe zones, EN/HI fonts, -14 LUFS loudness
├── schemas/reel-spec.schema.json       # Reusable bilingual Reel spec JSON schema
├── episodes/mixtures-reel-01/          # Pilot Class 9 Chemistry EN + HI Reel specs
├── scripts/
│   ├── build_narration.py              # Piper / Mithi / silent TTS + timeline.json sync
│   ├── build_subtitles.py              # Styled ASS vertical captions (Devanagari + Latin)
│   ├── qa_check.py                     # FFprobe verification (1080x1920, H.264, AAC, duration)
│   └── render_reel.py                  # Full orchestrator (audio → video → cover → QA)
└── templates/
    ├── manim/reel_chemistry_template.py    # 9:16 Manim chemistry scenes + cast rigs
    ├── playwright/render_interactive_cards.py # HTML/CSS/SVG + HarfBuzz Devanagari → MP4
    ├── remotion/                           # React/TypeScript kinetic vertical Reels
    └── blender/generate_chemistry_assets.py # Headless CPU 3D prop generator (PNG + GLB)
```

## Trigger a Cloud Render from Android 11 (No PC Needed)
1. Open this repository in Chrome or the GitHub Android app.
2. Tap **Actions → Render Vertical 9:16 Reels Studio → Run workflow**.
3. Choose:
   - `episode`: `mixtures-reel-01`
   - `language`: `both` (or `en` / `hi`)
   - `engine`: `manim`, `playwright`, `remotion`, or `all`
   - `tts`: `piper` (fast, free), `mithi` (multi-speaker neural), or `silent` (layout preview)
   - `include_blender_3d`: `true` to generate & overlay a lightweight 3D `H2O` molecule
4. When finished, download the artifact zip containing:
   - `storywise-<episode>-<engine>-en.mp4` & `-hi.mp4` (**1080×1920**, H.264/yuv420p, AAC `-14 LUFS`, `+faststart`)
   - `cover-*.png` thumbnails
   - `captions.srt` & styled `captions.ass`
   - `qa-report.json`
   - `3d/h2o.png` & `3d/h2o.glb`

## Local / Cloud CLI Usage
```bash
# English + Hindi via Manim + Piper + Blender 3D overlay
python3 reels-studio/scripts/render_reel.py --episode mixtures-reel-01 --lang en --engine manim --tts piper --blender-overlay reels-studio/build/3d/h2o.png
python3 reels-studio/scripts/render_reel.py --episode mixtures-reel-01 --lang hi --engine manim --tts piper --blender-overlay reels-studio/build/3d/h2o.png

# Fast HTML/SVG cards with crisp Devanagari shaping via Playwright
python3 reels-studio/scripts/render_reel.py --episode mixtures-reel-01 --lang hi --engine playwright --tts piper

# Kinetic React templates via Remotion
python3 reels-studio/scripts/render_reel.py --episode mixtures-reel-01 --lang en --engine remotion --tts piper
```

## Adding a New Reel Episode
1. Copy `reels-studio/episodes/mixtures-reel-01/` to a new folder (e.g. `atoms-reel-02/`).
2. Edit `en.json` and `hi.json` following `reels-studio/schemas/reel-spec.schema.json`.
3. Commit on your development branch and run the GitHub Actions workflow.
