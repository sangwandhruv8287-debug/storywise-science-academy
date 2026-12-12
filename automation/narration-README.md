# Bilingual narration preview builder

The two scene files contain separately written English and Hindi narration. GitHub Actions uses eSpeak NG to generate keyless synthetic WAV previews and UTF-8 SRT captions for timing and pipeline validation.

## Important quality boundary

These voices are synthetic, relatively robotic system voices. They are **not publication-ready voice acting** and must not be represented as final studio narration. Use them to check timing, language track separation and caption alignment. Before publication, replace them with approved human narration or a voice source whose usage rights and access are confirmed.

The script creates one WAV and one SRT per language, plus scene WAVs and voice metadata. It makes no network requests and requires no API key.
