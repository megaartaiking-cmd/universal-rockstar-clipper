# AGENTS.md — Universal Rockstar Clipper

Instructions for AI coding agents working in this repository. For using
Universal Rockstar Clipper as a clipping skill (rather than developing it), read
[`SKILL.md`](SKILL.md) instead.

## What this repo is

An original, universal clipping toolkit: find highlight moments in any
long video/stream and plan honest 9:16 clips. Agent-agnostic (Claude,
ChatGPT, Codex, Cursor, Hermes, OpenClaw, Gemini, anything else),
content-agnostic (gaming, podcast, sports, business, education, ...),
dependency-free (Python standard library only).

## Ground rules

- **Originality.** All code and text here is original. Do not copy code,
  prompts, playbooks, or wording from other clipping repos/products.
  Generic techniques (energy peaks, hook-first editing) are fine; copied
  expression is not.
- **Rights honesty.** Never add features or docs that help clip content
  without rights/permission/campaign authorisation, bypass DRM/paywalls,
  repost others' clips, bot views, or evade platform/campaign rules.
  Never promise views or earnings anywhere in code, docs, or examples.
- **No network, no keys.** The CLI must stay offline and standard-library
  only. It generates ffmpeg commands; it does not execute ffmpeg,
  download media, or call APIs.
- **Examples stay clean.** Sample transcripts/energy data must be invented
  or clearly licensed — no real creators' words, no copyrighted lyrics or
  commentary.

## Layout

```text
scripts/universal_rockstar_clipper.py   # the whole CLI: load, score, plan, export, ffmpeg-gen
tests/test_universal_rockstar_clipper.py
docs/                    # INSTALL.md, capabilities.md, rights-and-campaigns.md
playbooks/               # gaming.md, podcast.md, sports.md, business.md
examples/                # sample-transcript.csv, sample-energy.csv
SKILL.md                 # agent-facing skill (keep frontmatter valid)
README.md
```

## Working agreements

- Run the tests before and after changes:
  `python3 -m unittest discover -s tests -v`
- New behaviour needs a test. Bug fixes need a regression test.
- Keep public function names/signatures stable where reasonable
  (`load_transcript`, `load_energy_csv`, `load_wav_energy`,
  `find_highlights`, `plan_clips`, `ffmpeg_commands`, `main`).
- Scoring changes must stay topic-generic: signal words may cover
  excitement/payoff/emotion/laughter/insight/tension across domains, not
  one game/show/league. If a term only makes sense for one niche, it
  belongs in that playbook, not the scorer.
- Every export must keep the rights reminder and review checklist.
- Docs changes: if CLI flags change, update README, SKILL.md, and
  docs/INSTALL.md in the same commit.
- Style: type hints, docstrings on public functions, no third-party
  imports, line length ~88, f-strings over `%` formatting.

## Verifying a change

```bash
python3 -m unittest discover -s tests -v
python3 scripts/universal_rockstar_clipper.py plan \
  --transcript examples/sample-transcript.csv \
  --energy examples/sample-energy.csv \
  --count 3 --source demo.mp4 --source-duration 600 \
  --out /tmp/plan.json --md /tmp/plan.md --ffmpeg-out /tmp/render.sh
cat /tmp/plan.md /tmp/render.sh
```
