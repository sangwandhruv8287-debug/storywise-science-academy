#!/usr/bin/env python3
"""Run one manually requested Gemini review of an existing lesson script.

The API key is read only from GEMINI_API_KEY. It is never printed or saved.
The review is a draft aid, not a substitute for teacher/scientist review.
"""
from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.8-flash")
MAX_INPUT_CHARS = 24000
MAX_OUTPUT_TOKENS = 1800
MIN_REPORT_CHARS = 500


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python automation/gemini_lesson_review.py <lesson-folder>")
        return 2

    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        print("GEMINI_API_KEY is not available. Add it under repository Actions secrets.")
        return 2

    root = Path(sys.argv[1]).resolve()
    repo = Path.cwd().resolve()
    if repo not in root.parents:
        print("Lesson folder must be inside this repository.")
        return 2

    brief = root / "lesson-brief.md"
    script = root / "master-script.md"
    if not brief.is_file() or not script.is_file():
        print("The selected folder must contain lesson-brief.md and master-script.md.")
        return 2

    source = (
        "LESSON BRIEF\n"
        + brief.read_text(encoding="utf-8")
        + "\n\nMASTER SCRIPT\n"
        + script.read_text(encoding="utf-8")
    )
    if len(source) > MAX_INPUT_CHARS:
        print(f"Lesson input is too long ({len(source)} characters; limit {MAX_INPUT_CHARS}).")
        return 2

    prompt = """You are a cautious educational science script reviewer for a CBSE-aligned
school science video. Review the supplied lesson brief and master script.

Write a useful Markdown report of at least 500 characters. Include all six sections:
1. Overall readiness (Ready / Revise / Needs subject-expert review).
2. Scientific claims that need checking, with exact short quotations or scene references.
3. Potential misconceptions, oversimplifications, or unsafe experiment suggestions.
4. Age-appropriateness and clarity.
5. Hindi/English consistency issues if both languages appear.
6. A prioritized correction list.

Do not invent textbook citations or claim that you verified facts against current CBSE
documents. If evidence is insufficient, say so. Preserve the intended lesson scope.
This is an advisory review; explicitly state that a qualified teacher/subject expert
must approve scientific accuracy before publication.

LESSON MATERIAL:
""" + source

    url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": 0.2,
            "maxOutputTokens": MAX_OUTPUT_TOKENS,
        },
    }
    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "x-goog-api-key": api_key,
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(request, timeout=90) as response:
            result = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        # Do not echo request headers or environment variables.
        detail = exc.read().decode("utf-8", errors="replace")[:1200]
        print(f"Gemini API returned HTTP {exc.code}: {detail}")
        return 1
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        print(f"Gemini request failed: {type(exc).__name__}: {exc}")
        return 1

    candidates = result.get("candidates", [])
    if not candidates:
        print("Gemini returned no candidates; refusing to publish an empty review.")
        return 1

    candidate = candidates[0]
    finish_reason = candidate.get("finishReason", "UNKNOWN")
    parts = candidate.get("content", {}).get("parts", [])
    report = "\n".join(part.get("text", "") for part in parts if part.get("text")).strip()

    if finish_reason != "STOP":
        print(f"Gemini review was incomplete (finishReason={finish_reason}); no artifact will be accepted.")
        return 1
    if len(report) < MIN_REPORT_CHARS:
        print(
            f"Gemini review was too short ({len(report)} characters; "
            f"minimum {MIN_REPORT_CHARS}); no artifact will be accepted."
        )
        return 1

    output = Path("gemini-review-report.md")
    output.write_text(
        "# Gemini lesson review\n\n"
        f"- Model: {MODEL}\n"
        "- Status: AI-assisted review; expert approval still required.\n\n"
        + report
        + "\n",
        encoding="utf-8",
    )
    print(f"Review report created: {output} ({len(report)} characters; finishReason={finish_reason})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
