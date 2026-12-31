# Capabilities and fallbacks

Universal Rockstar Clipper is designed to degrade gracefully. The full pipeline uses a
transcript + audio energy + ffmpeg, but every missing piece has a fallback
that still produces a useful, honest clip plan. Never fake a missing
capability — say what was skipped and what that means for confidence.

## Capability matrix

| Capability | Full use | If missing |
|---|---|---|
| Timestamped transcript | Word-level scoring, hooks from real lines, boundary snapping | See "No transcript" |
| Audio (WAV or energy CSV) | Loudness peaks confirm/raise moments | Transcript-only scoring |
| Shell access | Run the CLI for exact scores/plans | Agent scores manually from the text |
| ffmpeg | Render 9:16 clips from generated commands | Hand over `plan.md` + commands for the user's editor |
| Video file access | Verify framing, captions, audio in renders | Plan from transcript; user verifies in their editor |
| Publishing access | Upload after explicit approval | Deliver files + captions/tags for manual posting |

## No transcript

In order of preference:

1. **Export captions** from the platform/editor (YouTube Studio, Premiere,
   CapCut, Descript, etc.) as SRT/VTT — usually one menu click.
2. **Transcribe locally** with any speech-to-text tool the user already
   has, exporting SRT/VTT/JSON segments. Universal Rockstar Clipper does not bundle a
   transcriber, to stay dependency-free and offline.
3. **Audio-only planning:** run the CLI with just `--wav` or `--energy`.
   You get ranked loud moments and clip ranges, but hooks will be generic
   placeholders — the user (or agent with video access) must watch those
   ranges and write true hooks before publishing.
4. **Manual notes:** if the user supplies rough timestamps + notes
   ("12:40 big comeback"), turn them into a TXT transcript
   (`[12:40] big comeback`) and plan from that. Mark scores as
   note-based, not measured.

## No audio / no energy data

Transcript-only scoring still works: excitement/payoff/emotion/laughter/
insight/tension words, exclamations, questions, capitals, and numbers.
Expect to miss purely visual or crowd-noise moments; say so, and suggest
the user skim the video for visual peaks the words don't capture.

## No shell (chat-only agent)

The agent applies SKILL.md manually: read the timestamped transcript,
rank moments using the same signal groups, and output the plan in the
SKILL.md contract (timecodes, hooks, captions, rights basis). It must not
claim it "ran the tool" or invent precise scores — label them estimates.
The user can later run the CLI to get exact, reproducible scores.

## No ffmpeg

The CLI still generates the render commands (`--ffmpeg-out render.sh`).
Options: install ffmpeg, paste the ranges/hooks into any editor
(CapCut/Premiere/DaVinci Resolve), or use the platform's own clip/shorts
editor. The plan (start/end/hook/caption) is editor-agnostic.

## No video access (transcript only)

Framing advice stays generic: default to the `blur` style (keeps the whole
frame), and warn that `crop` can cut off faces, HUDs, scorebugs, or
slides. The user checks the first render before batch-rendering the rest.

## Weak or no signal found

If nothing scores well, the CLI falls back to the loudest/longest moment
and labels it "review manually". An agent should do the same honestly:
report that the material has no obvious peaks, suggest a different
segment/episode, or ask what moment the user had in mind — never dress up
a flat moment with a misleading hook to make it look viral.

## Confidence language

- Transcript + audio agree: "strong candidate".
- One signal only: "candidate — worth a watch".
- Fallback/manual: "estimate — verify before editing".
- Always: no view or earnings predictions, at any confidence level.
