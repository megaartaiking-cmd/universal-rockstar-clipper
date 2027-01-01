# Playbook: Podcasts, interviews, and talks

For conversational audio/video: podcasts, interviews, panels, keynotes,
Q&As, livestream discussions. Words carry these clips, so the transcript
is the primary signal.

## Rights first

- Your show: confirm guest releases cover short-form clips and ads.
- Someone else's show: written permission or an authorised campaign only.
  Quoting a famous line is not a clipping licence.
- Music intros/outros and ad reads: usually cut them from clips unless
  you hold those rights too.

## What makes a conversation clip

- **Insight:** one clear idea, rule, or lesson stated crisply ("The
  mistake is X; do Y instead"). Highest save/share potential.
- **Story beat:** a 30–50s anecdote with a turn and a landing line.
- **Disagreement/tension:** respectful pushback with a resolution —
  never edit to fake a fight or reverse someone's meaning.
- **Laughter:** a genuinely funny exchange that works without setup lore.
- **Emotion:** a sincere, vulnerable moment the speaker would stand by
  out of context. If in doubt, ask the speaker.

Weak candidates: throat-clearing, sponsor reads, references to "earlier
in the episode", claims that need caveats the clip cuts off.

## Planning settings

```bash
python3 scripts/universal_rockstar_clipper.py plan \
  --transcript episode.srt --wav episode.wav \
  --count 5 --duration 50 --min-duration 25 --max-duration 75
```

- Slightly longer targets (45–60s) let an idea land; still cut ruthlessly
  to one idea per clip.
- Snap boundaries to complete sentences — the CLI already prefers cue
  edges; nudge ±2s so the first line is a hook, not "So, um, yeah".
- Laughter/emphasis energy helps, but a quiet, devastating line can score
  low on audio — skim the transcript for insight words the scorer flagged
  and for lines you remember.

## Framing (9:16)

- Single speaker: `crop` usually works; keep eyes in the upper third and
  leave caption room below the chin.
- Two speakers: `blur` fill, or an editor layout that cuts/ stacks
  speakers. Never crop so one speaker is half out of frame.
- Audio-only shows: waveform/audiogram or a clean title card with
  captions. Use artwork you own; don't imply a guest endorsed the clip.

## Hooks and titles

- Lead with the idea, not the guest's fame: "Why hiring fast backfires",
  then credit the speaker in the caption.
- Question hooks work when the clip answers them.
- Quote hooks must be verbatim. Paraphrase = caption, not quote marks.

## Review checklist

- [ ] Guest/show rights and releases confirmed
- [ ] Meaning preserved; no context reversal
- [ ] One idea, standalone, hook in first 2 seconds
- [ ] Speaker names/titles spelled correctly in captions
- [ ] Sensitive claims checked; caveats kept where fairness needs them
