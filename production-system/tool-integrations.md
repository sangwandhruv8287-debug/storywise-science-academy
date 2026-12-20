# Production tool integrations

This project uses four open-source components selected for the Class IX chemistry pilot.

## Integrated components

| Component | Upstream | Role in Storywise |
|---|---|---|
| HyperFrames | https://github.com/heygen-com/hyperframes | HTML/CSS/JS scene composition and deterministic MP4 rendering |
| FFmpeg Skill | https://github.com/kajisho5/ffmpeg-skill | Probe-first media editing, audio mix, subtitles, aspect-ratio exports and delivery verification |
| Motion Skills | https://github.com/iart-ai/motion-skills | Storyboard, explainer-video art direction, animation principles, Manim and WebGL skill references |
| Three.js Skills | https://github.com/full-stack-skills/threejs-skills | Reusable 3D scene, camera, lighting, materials and animation guidance |

## How they fit

- HyperFrames is the HTML-native video renderer. Its open-source CLI/framework is used; hosted AI generation, cloud rendering, paid models and credit-based features are not required by this workflow.
- FFmpeg Skill provides editing recipes and executable tooling around FFmpeg. GitHub Actions installs FFmpeg and runs its upstream contract tests; production outputs are checked with ffprobe.
- Motion Skills is an agent-skill collection. We select relevant educational explainer, motion art-direction, animation-principles, Manim and WebGL references. Its optional iArt hosted MCP is NOT used (that path can require a Pro/Ultra/Max plan and API key).
- Three.js Skills is reference material for 3D animation code. It is checked out and validated as an upstream skill collection; no online 3D asset service is required.

## Workflow and device constraints

All integration tests run on GitHub-hosted Ubuntu runners. No desktop installation or local GPU is required on the Android phone. The repository keeps Manim and Piper as existing parallel components; this integration does not silently replace them.

## Cost and permissions

- No HeyGen generation credits, paid API keys, cloud AI model calls, or external account credentials are used.
- GitHub Actions minutes, artifact storage and upstream download bandwidth are subject to GitHub's account limits.
- Upstream repositories are fetched at their default branches in the validation workflow. For reproducible releases, pin tested upstream commits after the first successful validation.
- Review each upstream licence and model licence before redistribution or commercial publication. HyperFrames is Apache-2.0; FFmpeg Skill is MIT; Motion Skills is MIT; Three.js Skills is Apache-2.0.

## Acceptance tests

1. Install Node.js 22 and FFmpeg, initialize a minimal HyperFrames project, lint and render a short test MP4.
2. Run FFmpeg Skill's contract test and doctor; process a generated sample clip and verify output streams.
3. Fetch the Motion Skills repository and verify the explainer-video, motion-art-direction and animation-principles skills are present.
4. Fetch Three.js Skills and verify its animation, scenes, camera, lights and materials skills are present.
5. Upload test output and a machine-readable report as a GitHub Actions artifact.

A passing integration test proves the tools can be installed and invoked in CI. It does not by itself approve an educational episode for publication.
