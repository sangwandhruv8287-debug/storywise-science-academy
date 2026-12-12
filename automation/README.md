# Subscription-only production automation

## Goal

Automate everything that can be reliably automated with the subscriptions and services already selected, without introducing paid API usage or pretending that a consumer app subscription is an API.

## Current constraint

Google AI Plus includes access to the Gemini app and Google Flow, with plan-specific usage limits and credits. These are consumer app benefits. They do **not** automatically provide a Gemini Developer API key, API billing, or a supported unattended Flow endpoint.

Official plan information:
- https://support.google.com/googleone/answer/16882689
- https://gemini.google/in/subscriptions/?hl=en-IN

Therefore, this repository must not attempt to automate Gemini or Flow by scraping, browser-botting, sharing cookies, or storing Google account passwords. That would be fragile and could violate service terms.

## What can run automatically now

GitHub Actions can:
1. Check that lesson planning files exist and are non-empty.
2. Check basic production readiness and flag missing Hindi/English deliverables.
3. Run on pushes, pull requests, or manual dispatch.
4. Report results in the Actions log without requiring any API key.
5. Later run local, deterministic media-processing scripts when source assets are committed or otherwise supplied to the runner.

## What remains subscription-app/manual

Until Google provides a supported integration that is included in the user's existing plan, these steps remain user-operated in the Gemini/Flow interfaces:
- Generate and approve character reference images.
- Generate and approve video clips.
- Export generated media into the project asset folders.

This is an honest integration boundary, not a claim that the whole video can already be generated unattended.

## Planned pipeline

1. Curriculum and lesson documents — GitHub.
2. Preflight and completeness checks — GitHub Actions (automated now).
3. Script/storyboard drafting — ChatGPT/Gemini app, with approved documents committed to GitHub.
4. Character/image/video generation — Google Flow app, within existing subscription credits.
5. Media packaging and deterministic assembly — GitHub Actions or a local editor workflow, once approved source media exists.
6. Human review — required for scientific accuracy, continuity, pronunciation, licensing, and final publication.

## Secrets policy

- Do not commit API keys, cookies, passwords, OAuth tokens, or personal credentials.
- No Google API secret is required for the current preflight workflow.
- If an officially supported API becomes available and is intentionally enabled later, add its key through GitHub **Settings → Secrets and variables → Actions**. Never put it in a public file or chat.
- The workflow must not print secret values.

## Running the preflight

Open the repository's **Actions** tab and run **Lesson preflight** using **Run workflow**, or push a lesson change. It uses GitHub-hosted runners and requires no local Android setup.

## Optional Gemini API lesson review

A separate, manual-only workflow is available at:
`.github/workflows/gemini-lesson-review.yml`.

It uses the repository Actions secret `GEMINI_API_KEY` and the Gemini Developer API to produce an advisory review report for a lesson. It does not modify lesson files or publish anything.

Safety and quality controls:
- The workflow is started manually; it does not run on every push.
- The confirmation input defaults to **false**. The job runs only when the user explicitly checks the API-call confirmation.
- It makes one text-generation request, caps lesson input at 24,000 characters and requested output at 1,800 tokens, and does not enable search grounding.
- The script rejects responses that are not complete (`finishReason` must be `STOP`) or are shorter than 500 characters. An incomplete response fails the job instead of being presented as a completed review.
- The report is uploaded as a GitHub Actions artifact for 14 days.
- The API key is passed through the Actions secret environment and is never written to the repository or printed.
- Manual confirmation and output limits reduce risk but do not guarantee zero charges. Free-tier availability, rate limits, model access, and billing depend on the Google API project. Review Google's current [Gemini API pricing](https://ai.google.dev/gemini-api/docs/pricing) before running it.

To use it: open **Actions → Gemini lesson review → Run workflow**, keep the default lesson folder or enter another lesson folder, and explicitly confirm the API call. If confirmation is left false, no Gemini request is made.

The AI review is not proof of scientific accuracy. A qualified teacher or subject expert must verify the lesson before publication.

## Pilot lesson production files

- `lessons/class-09/mixtures-separation/scientific-qa-notes.md` — editorial science checks and pre-publication sign-off.
- `lessons/class-09/mixtures-separation/google-flow-scene-prompts.md` — nine scene-by-scene prompts for user-operated Google Flow generation.
