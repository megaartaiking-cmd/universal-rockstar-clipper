# Universal Rockstar Clipper

**Turn any long video into a short-clip plan — with any AI agent.**

Universal Rockstar Clipper is an original, agent-agnostic toolkit for finding the strongest
moments in a stream, podcast, match, lesson, talk, interview, or any other
long recording, and planning vertical (9:16) clips around them. It is not
tied to one game, one creator, one platform, or one AI product: if your
agent can read Markdown and run Python, it can use Universal Rockstar Clipper.

It ships as:

- a **skill** ([`SKILL.md`](SKILL.md)) any agent can load,
- **agent instructions** ([`AGENTS.md`](AGENTS.md)) for coding agents,
- a **standard-library-only Python CLI** ([`scripts/universal_rockstar_clipper.py`](scripts/universal_rockstar_clipper.py))
  — no installs, no API keys, no network calls,
- **playbooks** for gaming, podcasts, sports, and business content,
- honest **rights and campaign rules** (below) baked into every export.

## What it does

1. **Analyze** — score moments from a transcript (CSV/SRT/VTT/TXT/JSON),
   an audio-energy CSV, and/or a PCM WAV file. Excitement, payoff, emotion,
   laughter, insight, tension, emphasis, and loudness peaks all count;
   when the words *and* the audio spike together, the moment ranks higher.
2. **Plan** — turn the best moments into non-overlapping clips with a start,
   end, peak, hook (for the first two seconds / on-screen text), caption,
   title options, hashtag ideas, and the reasons each moment was picked.
   Boundaries snap to transcript cue edges so clips rarely start
   mid-sentence. Export as JSON (for tools) and Markdown (for humans).
3. **Render commands** — generate ready-to-run 9:16 (1080×1920) `ffmpeg`
   commands in three styles: blurred-background fill, centre crop, or
   fit-with-bars, with optional burned-in captions. The CLI only *writes*
   the commands; it never runs ffmpeg, so ffmpeg is optional until you
   actually render.

## Quick start

```bash
git clone https://github.com/megaartaiking-cmd/universal-rockstar-clipper.git
cd universal-rockstar-clipper

# 1. See the strongest moments in the bundled example
python3 scripts/universal_rockstar_clipper.py analyze \
  --transcript examples/sample-transcript.csv \
  --energy examples/sample-energy.csv

# 2. Plan 3 clips and export JSON + Markdown + ffmpeg commands
python3 scripts/universal_rockstar_clipper.py plan \
  --transcript examples/sample-transcript.csv \
  --energy examples/sample-energy.csv \
  --count 3 --duration 45 \
  --source my-stream.mp4 --source-duration 600 \
  --out plan.json --md plan.md --ffmpeg-out render.sh

# 3. Review plan.md, fix hooks/captions, confirm your rights, then render
sh render.sh        # requires ffmpeg; produces clips/clip-01.mp4, ...
```

Use your own material by swapping in your transcript (export SRT/VTT from
your editor or transcription tool), an energy CSV (`time,energy`), or a
WAV of the audio track:

```bash
python3 scripts/universal_rockstar_clipper.py plan --transcript captions.srt --wav audio.wav --count 5
```

## Using it with your AI agent

Point any agent at this repo and ask it to follow [`SKILL.md`](SKILL.md).
Per-tool setup (Claude, ChatGPT, Codex, Cursor, Hermes, OpenClaw, Gemini,
and a generic path for everything else) is in
[`docs/INSTALL.md`](docs/INSTALL.md). What to do when your agent lacks a
capability — no shell, no ffmpeg, no transcript — is in
[`docs/capabilities.md`](docs/capabilities.md).

Example prompts:

- "Use Universal Rockstar Clipper on my podcast transcript and plan 5 clips under 60s."
- "Score this match commentary SRT plus the WAV, rank the top 10 moments."
- "Make a clip plan for this lesson, hooks must be accurate, no clickbait."

## Playbooks

| Playbook | Best for |
|---|---|
| [`playbooks/gaming.md`](playbooks/gaming.md) | Streams and gameplay of any title |
| [`playbooks/podcast.md`](playbooks/podcast.md) | Podcasts, interviews, talks |
| [`playbooks/sports.md`](playbooks/sports.md) | Matches, races, commentary |
| [`playbooks/business.md`](playbooks/business.md) | Lessons, webinars, product demos, founder content |

## Rights, campaigns, and honesty

Clipping is only legitimate when you have the right to clip. Before
publishing anything planned with this tool:

- **Own it, license it, or get permission.** Only clip material you own,
  have written permission for, or that a campaign/licence explicitly
  allows you to clip. "Everyone else clips them" is not permission, and
  fair use is a legal defence, not a guarantee — when in doubt, ask the
  rights holder.
- **Follow campaign rules exactly.** If a brand/creator campaign allows
  clipping, obey its platform, tagging, disclosure (`#ad` where required),
  minimum-view, originality, and no-reposting/no-botting rules. Rules
  differ per campaign; read the current ones, not a screenshot of old ones.
- **Keep hooks honest.** A hook must describe what actually happens in the
  clip. No fake outcomes, no misleading thumbnails/text, no impersonation.
- **No guaranteed results.** Scores are heuristics based on words and
  loudness. Nothing here guarantees views, followers, or earnings, and
  anyone promising otherwise is selling something.

Full guidance: [`docs/rights-and-campaigns.md`](docs/rights-and-campaigns.md).
Every JSON/Markdown export repeats a short rights reminder and a review
checklist so the check happens at publish time, not just in this README.

## Repository layout

```text
universal-rockstar-clipper/
├── README.md                  # this file
├── SKILL.md                   # loadable skill for any AI agent
├── AGENTS.md                  # instructions for coding agents
├── LICENSE                    # MIT
├── SECURITY.md
├── docs/
│   ├── INSTALL.md             # Claude/ChatGPT/Codex/Cursor/Hermes/OpenClaw/Gemini/generic
│   ├── capabilities.md        # capability matrix + fallbacks
│   └── rights-and-campaigns.md
├── playbooks/                 # gaming, podcast, sports, business
├── scripts/universal_rockstar_clipper.py     # stdlib-only CLI (analyze / plan / ffmpeg)
├── examples/                  # sample transcript + energy CSV
└── tests/test_universal_rockstar_clipper.py  # unittest suite
```

## Development

```bash
python3 -m unittest discover -s tests -v   # 27 tests, stdlib only
python3 scripts/universal_rockstar_clipper.py --help
```

Contributions welcome — see [`CONTRIBUTING.md`](CONTRIBUTING.md). Please
keep the CLI dependency-free and keep examples original (your own words,
your own recordings, or clearly licensed material).

## License

MIT © Dan ([megaartaiking-cmd](https://github.com/megaartaiking-cmd)).
See [`LICENSE`](LICENSE). The MIT license covers this toolkit's code and
text only — it grants no rights to any video you clip with it.
