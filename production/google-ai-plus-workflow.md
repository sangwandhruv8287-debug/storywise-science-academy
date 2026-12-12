# Google AI Plus Workflow — Storywise Science Academy

**Current production target:** Class IX Chemistry pilot — Exploring Mixtures and their Separation  
**User setup:** Android phone; Google AI Plus subscription  
**Approach:** Use included app features and Flow credits first. Do not assume API access.

## What the subscription gives this workflow

Google's current India plan information lists Google AI Plus benefits including increased Gemini app access and Google Flow access. Google Flow is a creative studio supporting text-to-image, image-to-image, text-to-video, ingredients-to-video and frames-to-video workflows. Google Flow Help currently lists 200 additional monthly Flow credits for Google AI Plus members, in addition to the daily free Flow credits. Credit costs depend on the selected model and output settings; limits can change. Check the live credit balance and in-product cost before every generation.

Official references:
- India plan: https://gemini.google/in/subscriptions/?hl=en-IN
- Google AI Plus benefits: https://support.google.com/googleone/answer/16882689?hl=en-IN
- Flow credit balance and costs: https://support.google.com/flow/answer/16526234?co=GENIE.Platform%3DAndroid&hl=en-IN
- Flow getting started: https://support.google.com/flow/answer/16353333?hl=en

## Important distinction: subscription vs API

Google AI Plus gives access to consumer apps and plan-specific limits. It does **not** automatically provide a Gemini API key, API project, or unlimited API calls. We do not need a Gemini API key for the initial manual workflow below. API integration is a later optional engineering task with separate setup, billing/quotas and security requirements.

Never paste an API key into a public repository, prompt, chat, or generated image. If API automation is ever added, store secrets in a secure secret manager or encrypted environment variables.

## Android-first workflow

1. Open the Gemini app and sign in with the Google account that owns Google AI Plus.
2. Use Gemini to refine lesson explanations, check age-appropriate wording and draft bilingual narration. Verify science facts against the approved CBSE curriculum and trusted references.
3. Open Google Flow at https://flow.google/ (or the official Flow app if available on the device). Confirm the same Google account is signed in.
4. Open the account menu and check remaining Flow credits and the next refresh date.
5. Generate still character references first. Use one character per generation and save the approved reference.
6. Generate the empty Chemistry lab environment separately.
7. Use the approved character/environment images as references or ingredients for short clips. Avoid spending credits on a full 3–5 minute video in one request.
8. Generate short shots, review each one, and keep only usable takes. Track credits spent.
9. Assemble clips, 2D labels, equations, Hindi/English voice tracks and subtitles in a separate editor.
10. Save approved prompts, scripts, asset notes and final export metadata in this repository. Store large media in an appropriate drive; add links only when sharing permissions are suitable.

## Credit-saving rules

- Start with still images and simple reference sheets before video.
- Generate one test image per character; revise the prompt before producing variations.
- Do not regenerate an approved character from scratch. Reuse its reference image.
- Use short clips (for example, a few seconds per shot) and test low-cost settings first.
- Check the exact in-product credit estimate; model and resolution can change the cost.
- Do not spend credits on text-heavy graphics. Add labels, formulas and captions in an editor for accuracy.
- Keep a simple generation log: date, asset ID, model, duration/resolution, estimated credits, actual credits, approved/rejected.

## Recommended production split

| Task | Primary tool | Reason |
|---|---|---|
| Research and script drafts | Gemini app + ChatGPT | No API integration required |
| Character and environment stills | Google Flow image generation | Establish reusable visual references |
| Short animated shots | Google Flow video generation | Generate scene fragments, not whole lessons |
| Chemical symbols, diagrams and labels | Editable 2D graphics/editor | Exact scientific notation and legibility |
| Hindi and English narration | Recorded or approved TTS tracks | Separate language versions |
| Final edit and export | Phone-friendly video editor | Combine shots, graphics, narration and captions |
| Versioned production documents | GitHub repository | Track prompts, scripts and approvals |

## Quality and safety gate

- Check scientific details and CBSE scope before visual generation.
- Keep the same approved character reference across scenes.
- Review hands, faces, glassware, liquid behavior and continuity frame by frame.
- Never rely on generated text for chemical formulae, equations or Hindi spelling; overlay verified text separately.
- Do not depict unsafe experiments or unsupervised heating/chemical handling.
- Confirm usage rights and terms for any generated or third-party asset before publication.

## First production batch

1. Dhruv neutral full-body reference.
2. Diya neutral full-body reference.
3. Professor Meera neutral full-body reference.
4. SciBot neutral design reference.
5. Main Chemistry laboratory, empty.
6. Demonstration tabletop, empty.
7. Muddy-water, salt-solution and milk sample props.
8. One 5–8 second test shot after references are approved.

**Status tracking:** Prompt files are production instructions, not finished or approved artwork. Mark an asset approved only after human review.
