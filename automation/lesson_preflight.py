#!/usr/bin/env python3
"""No-API preflight checks for Storywise Science Academy lesson folders."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
LESSONS = ROOT / "lessons"
REQUIRED = ("lesson-brief.md", "master-script.md", "storyboard.md")
OPTIONAL = ("scene-visual-plan.md", "asset-breakdown.md")


def main() -> int:
    if not LESSONS.exists():
        print("ERROR: lessons/ directory is missing.")
        return 1

    lesson_dirs = sorted(
        path.parent
        for path in LESSONS.rglob("lesson-brief.md")
        if path.is_file()
    )
    if not lesson_dirs:
        print("ERROR: no lesson folders containing lesson-brief.md were found.")
        return 1

    errors = []
    warnings = []
    print(f"Found {len(lesson_dirs)} lesson package(s).")

    for folder in lesson_dirs:
        rel = folder.relative_to(ROOT)
        print(f"\n## {rel}")
        for filename in REQUIRED:
            path = folder / filename
            if not path.is_file():
                errors.append(f"{rel}: missing {filename}")
                print(f"FAIL  missing {filename}")
            elif not path.read_text(encoding="utf-8").strip():
                errors.append(f"{rel}: empty {filename}")
                print(f"FAIL  empty {filename}")
            else:
                print(f"PASS  {filename}")

        for filename in OPTIONAL:
            path = folder / filename
            if path.is_file() and path.read_text(encoding="utf-8").strip():
                print(f"PASS  optional {filename}")
            else:
                warnings.append(f"{rel}: {filename} not yet present")
                print(f"WARN  optional {filename} not yet present")

        script = folder / "master-script.md"
        if script.is_file():
            text = script.read_text(encoding="utf-8").lower()
            if "hindi" not in text or "english" not in text:
                warnings.append(f"{rel}: confirm separate Hindi and English narration deliverables")
                print("WARN  confirm separate Hindi and English narration deliverables")

    print("\n## Summary")
    print(f"Errors: {len(errors)}")
    print(f"Warnings: {len(warnings)}")
    for item in errors:
        print(f"ERROR: {item}")
    for item in warnings:
        print(f"WARNING: {item}")

    if errors:
        print("\nPreflight FAILED. Fix required files before production handoff.")
        return 1

    print("\nPreflight PASSED. This checks document readiness only; it does not certify scientific accuracy or render a video.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
