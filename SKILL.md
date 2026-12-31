---
name: universal-rockstar-clipper
description: Find highlight moments in any stream, podcast, match, lesson, or long video and plan honest 9:16 clips (start/end/hook/caption/titles) with JSON/Markdown export and ffmpeg render commands. Use when a user asks to clip, cut shorts/reels from, find viral/best moments in, or repurpose long-form video or audio they have rights to.
license: MIT
---

# Universal Rockstar Clipper

Universal clipping workflow for any AI agent and any kind of long video:
gaming streams, podcasts, interviews, sports, lessons, webinars, talks,
product demos. Not tied to a game, creator, platform, or AI product.

## Non-negotiables (check first, every time)

1. **Rights before clips.** Only plan/publish clips from material the user
   owns, has written permission for, or that a campaign/licence explicitly
   allows them to clip. If rights are unclear, ask; do not assume fair use
   or "everyone clips this" makes it fine. Never download or rip content
   the user does not have lawful access to, and never bypass paywalls,
   DRM, or access controls.
2. **Campaign rules are exact.** If this is campaign clipping, read the
   campaign's current rules and follow them precisely: allowed platforms,
   required tags/mentions, `#ad`/paid-partnership disclosure, minimum
   views/length, originality, no reposting, no botting, no duplicate or
   near-duplicate posts. If two rule screens disagree, follow the stricter.
3. **Honest hooks.** Hooks, titles, captions, and on-screen text must
   describe what actually happens in the clip. No invented outcomes,
   fake reactions, misleading context, or impersonation.
4. **No promises.** Scores are heuristics. Never guarantee views,
   virality, followers, or earnings.

## Inputs to gather

- The source video/audio the user has rights to (or just its transcript).
- A transcript with timestamps if available: CSV, SRT, VTT, TXT, or JSON.
- Optional: an audio-energy CSV (`time,energy`) or a PCM WAV of the audio.
- Target: clip count, duration range (default 15–60s, target 45s),
  platform, and the right playbook in `playbooks/` (gaming, podcast,
  sports, business).

If an input is missing, use the fallbacks in `docs/capabilities.md`
instead of stopping — e.g. transcript-only scoring, or asking the user to
export captions from their editor.

## Workflow

1. **Confirm rights/campaign** in one line with the user (own content,
   permission, or campaign name + rules). Record it in your reply/plan.
2. **Analyze** the material:
   ```bash
   python3 scripts/universal_rockstar_clipper.py analyze \
     --transcript captions.srt --wav audio.wav --top 10 --out highlights.json
   ```
   (`--energy energy.csv` can replace or supplement `--wav`.)
3. **Plan** clips, choosing count/duration from the user's goal and the
   playbook:
   ```bash
   python3 scripts/universal_rockstar_clipper.py plan \
     --transcript captions.srt --wav audio.wav \
     --count 5 --duration 45 \
     --source source.mp4 --source-duration <seconds> \
     --out plan.json --md plan.md --ffmpeg-out render.sh
   ```
4. **Review like an editor, not a scorer.** For each planned clip check:
   - Does it make sense standalone, without the rest of the video?
   - Is the hook true and understandable in the first 2 seconds?
   - Does it start/end on complete thoughts (adjust ± a few seconds)?
   - Are names, numbers, and claims in the caption correct?
   - Is anything defamatory, private, or taken out of context? Cut it.
   Rewrite weak hooks/captions in the user's voice; keep them accurate.
5. **Render** only after review: run the generated `ffmpeg` commands
   (styles: `blur` = blurred fill, keeps whole frame; `crop` = centre
   crop, check faces/HUD/scorebug; `fit` = black bars). Add captions —
   burned-in clip-relative subtitles via `--subtitles`, or the platform's
   caption tool. Verify each output: 1080×1920, audio present, no frozen
   or black frames, captions in sync.
6. **Publish only with explicit approval**, with the campaign's tags and
   disclosures, one original edit per post. Report back with the plan,
   file paths/links, and what was verified.

## CLI reference

```text
universal_rockstar_clipper.py analyze --transcript T [--energy E] [--wav W] [--top N] [--out highlights.json]
universal_rockstar_clipper.py plan    --transcript T [--energy E] [--wav W] --count N --duration S
                       [--min-duration S] [--max-duration S]
                       [--source VIDEO] [--source-duration S]
                       [--out plan.json] [--md plan.md]
                       [--ffmpeg-out render.sh] [--style blur|crop|fit]
universal_rockstar_clipper.py ffmpeg  --plan plan.json --source VIDEO
                       [--style blur|crop|fit] [--subtitles caps.srt] [--out render.sh]
```

The CLI is Python 3.9+ standard library only. It writes ffmpeg commands;
it never runs ffmpeg or touches the network.

## Output contract

Always hand back:

- the ranked moments with timecodes and why each scored well,
- the clip plan (start/end/duration/hook/caption/title options),
- the rights/campaign basis you confirmed,
- file paths for `plan.json`, `plan.md`, and any rendered clips,
- anything you could not verify (e.g. no audio track to check loudness).

## Playbooks

- `playbooks/gaming.md` — any game/stream; protect HUD, facecam, chat.
- `playbooks/podcast.md` — insight/laughter/story beats; speaker framing.
- `playbooks/sports.md` — build-up + payoff; scorebug and replay care.
- `playbooks/business.md` — lessons, demos, founder content; claims care.
