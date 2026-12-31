# Changelog

All notable changes to Universal Rockstar Clipper are documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/);
versioning follows [Semantic Versioning](https://semver.org/).

## [1.0.0] - 2026-12-31

### Added

- Original universal clipping skill (`SKILL.md`) for any AI agent and any
  stream/video category, with rights/campaign rules as a hard gate.
- Standard-library-only Python CLI (`scripts/universal_rockstar_clipper.py`):
  - `analyze` — score highlight moments from a transcript
    (CSV/SRT/VTT/TXT/JSON), an audio-energy CSV, and/or a PCM WAV file.
  - `plan` — non-overlapping clip plans with start/end/peak/hook/caption/
    title options/hashtag ideas, exported as JSON and Markdown with a
    rights reminder and review checklist.
  - `ffmpeg` — generated 9:16 (1080×1920) render commands in blur, crop,
    and fit styles, with optional burned-in captions. Commands are
    written, never executed by the tool.
- Install guide for Claude, ChatGPT, Codex, Cursor, Hermes, OpenClaw,
  Gemini, and generic agents (`docs/INSTALL.md`).
- Capabilities matrix with fallbacks (`docs/capabilities.md`) and honest
  rights/campaign guidance (`docs/rights-and-campaigns.md`).
- Playbooks for gaming, podcasts, sports, and business content.
- Sample transcript/energy data and a 27-test unittest suite.
