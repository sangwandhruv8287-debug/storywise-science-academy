# Manim + Stickman Video Director integration

## Decision

Use a **Manim-first, keyless rendering pipeline** for the first Chemistry pilot. Borrow scene-planning and production-orchestration ideas from Stickman Video Director, but do not assume its full application is installed or compatible with GitHub Actions.

- Manim Community Edition: deterministic scientific diagrams and motion.
- Storywise scene plan: character beats, shot direction and continuity.
- eSpeak NG: temporary keyless Hindi and English narration previews.
- SRT: separate scene-aligned caption tracks for both languages.
- FFmpeg: media inspection and later assembly.
- GitHub Actions: hosted Linux rendering; no Android installation required.
- Google Flow: optional source of approved character/3D clips, only when the user chooses to spend included subscription credits. It is not controlled by this workflow.

## Phone compatibility

The Android phone is the control surface only: repository and Actions can be opened in a mobile browser. Rendering happens on a GitHub-hosted Ubuntu runner. No Blender, Python, Node.js, Termux or local GPU is required on the phone.

## Current proof of concept

The manually/automatically triggered workflow installs Manim, FFmpeg and eSpeak NG on a GitHub-hosted runner. It renders a silent 480p/15fps animation preview and creates two independent narration previews from the reviewed lesson script:

- `build/narration/en/narration.wav` and `captions.srt`
- `build/narration/hi/narration.wav` and `captions.srt`

The MP4 and narration assets are checked and uploaded as the `storywise-chemistry-bilingual-preview` artifact for 14 days.

The workflow makes no external model/API requests, uses no API key and does not consume Google Flow credits. GitHub-hosted runner availability and usage are subject to GitHub's current plan and Actions limits.

## Voice quality boundary

eSpeak NG is a free, offline, synthetic voice. It is useful for checking language-track separation, rough pacing and caption timing. It is robotic and is **not approved final voice acting**. Replace it with reviewed human narration or a properly licensed voice source before publication. The Hindi narration also needs review by a fluent science educator.

## What this version does NOT do

- It is not yet a 3–5 minute finished lesson.
- It does not mux the narration onto the silent visual preview because the current Manim preview is only a short proof-of-concept and the visual scenes have not yet been timed to the full narration.
- It does not run the Stickman Video Director application itself.
- It does not generate photorealistic or 3D character footage.
- It does not certify scientific accuracy or replace teacher review.

Next production stage: expand the Manim animation to the nine storyboard scenes, align each visual scene to the generated narration duration, then create separate Hindi and English MP4s with captions. Keep final voice recording and qualified review as publication gates.

## Scientific guardrails

- Ordinary filter paper does not remove dissolved salt from salt water.
- Filtration is demonstrated with insoluble suspended particles.
- A particle diagram is explicitly labelled as a simplified model.
- Milk is an emulsion-type colloid; do not describe it as a true solution.
- Chromatography results depend on the ink and solvent.
- Heating and distillation are depicted only as controlled, teacher-supervised laboratory demonstrations.
- The full lesson distinguishes the goal of recovering a solute from recovering a solvent.

## Reproducibility

Manim is pinned in `requirements-render.txt`. The workflow is triggered by relevant production-file pushes or manual dispatch. Render outputs are uploaded as an Actions artifact and are not committed to Git history.
