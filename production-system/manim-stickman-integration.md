# Manim + Stickman Video Director integration

## Decision

Use a **Manim-first, keyless rendering pipeline** for the first Chemistry pilot. Borrow the scene-planning and production-orchestration ideas from Stickman Video Director, but do not assume its full application is installed or compatible with GitHub Actions.

- Manim Community Edition: deterministic scientific diagrams and motion.
- Storywise scene plan: character beats, camera/story direction and continuity.
- FFmpeg: media inspection and later assembly.
- GitHub Actions: hosted Linux rendering; no Android installation required.
- Google Flow: optional source of approved character/3D clips, only when the user chooses to spend included subscription credits. It is not controlled by this workflow.

## Phone compatibility

The Android phone is the control surface only: the user can open the repository and Actions page in a mobile browser. Rendering happens on a GitHub-hosted Ubuntu runner. No Blender, Python, Node.js, Termux or local GPU is required on the phone.

## Current proof of concept

Run **Actions → Render chemistry animation preview → Run workflow** and enable the confirmation checkbox. The workflow installs Manim and FFmpeg on a GitHub-hosted runner, renders a short silent 480p/15fps visual preview, checks the MP4 and uploads it as an artifact for 14 days.

This workflow makes no external model/API requests, uses no API key and does not consume Google Flow credits. GitHub-hosted runner availability and usage are subject to GitHub's current plan and Actions limits.

## What this first version does NOT do

- It is not yet a 3–5 minute finished lesson.
- It has no Hindi or English narration, generated character performances, or licensed music.
- It does not run the Stickman Video Director application itself.
- It does not generate photorealistic or 3D character footage.
- It does not certify scientific accuracy or replace teacher review.

The first render validates the rendering and artifact-delivery path. After inspecting it, expand the storyboard into timed Manim scenes, add separately reviewed Hindi/English narration and subtitles, then assemble the complete episode. Do not add paid APIs or secret-dependent steps without explicit approval.

## Scientific guardrails for this pilot

- Ordinary filter paper does not remove dissolved salt from salt water.
- Filtration is demonstrated with insoluble suspended particles.
- A particle diagram is explicitly labelled as a simplified model.
- The preview does not depict heating or an unsupervised experiment.
- The full lesson must retain the distinction between solution, suspension and colloid, and between recovering a solute and recovering a solvent.

## Reproducibility

Manim is pinned in `requirements-render.txt`. The workflow is manually triggered and confirmation-gated to avoid unnecessary runner use. The render is uploaded as an Actions artifact and is not committed to Git history.
