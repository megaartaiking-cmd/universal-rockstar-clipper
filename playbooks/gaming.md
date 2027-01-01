# Playbook: Gaming (any title, any stream)

For gameplay streams and recordings of any game — shooters, sports games,
RPGs, racing, horror, sandbox, esports, speedruns. The scorer is
game-agnostic; this playbook adds the editorial judgment.

## Rights first

- Your own stream/recording: check the game's streaming/content policy and
  any music you played (in-game radio and background tracks are a common
  claim source).
- Someone else's stream: only with their written permission or a campaign
  that authorises clipping that source. See
  [`../docs/rights-and-campaigns.md`](../docs/rights-and-campaigns.md).

## What makes a gaming clip

- **Payoff moments:** clutch plays, comebacks, first clears, rare drops,
  photo finishes, last-second wins — setup (≤10s) → payoff → reaction.
- **Reaction moments:** genuine shock/laughter/fear. The facecam reaction
  is often the clip; keep it visible.
- **Fail/funny moments:** physics bugs, friendly fire, misreads — honest
  framing, not mocking other players.
- **Skill/knowledge moments:** a tip, route, or mechanic explained in one
  breath. Great for search-driven clips.

Weak candidates: long looting/travel with no commentary, menu screens,
inside jokes that need ten minutes of context, moments that only read
well with the full HUD and chat history.

## Planning settings

```bash
python3 scripts/universal_rockstar_clipper.py plan \
  --transcript stream-captions.srt --wav stream-audio.wav \
  --count 5 --duration 35 --min-duration 15 --max-duration 60
```

- Shorter targets (30–45s) suit payoff clips; keep the peak ~1/3 in so
  viewers get the setup fast.
- Audio energy is gold here: screams, laughter, and callouts spike before
  the transcript shows why. Always pair `--wav`/`--energy` if available.
- Chat hype (if you have a chat log with timestamps) is a third signal —
  skim it manually around candidate peaks; do not scrape chat against
  platform terms.

## Framing (9:16)

- Default `blur` style keeps gameplay + facecam + HUD all visible.
- `crop` only when the action is centre-screen and the facecam/HUD are
  disposable — check kill feeds, health bars, minimaps, and subtitles.
- If your editor allows it, a stacked layout (gameplay top, facecam
  bottom) beats both; the plan's ranges/hooks carry over unchanged.
- Captions: large, high-contrast, word-highlighted if your editor does
  it; keep them off the HUD's critical corners.

## Hooks and titles

- Name the stakes, truthfully: "1 HP and the whole squad watching",
  "First try after 40 deaths" (only if true).
- Game + mode/map in the caption helps discovery; don't stuff keywords
  for games not in the clip.
- No fake "world record / impossible / banned" claims.

## Review checklist

- [ ] Rights/music/game policy checked
- [ ] Payoff understandable without stream context
- [ ] Facecam + essential HUD visible in 9:16
- [ ] Hook true; no other player harassed or doxxed (names/voices)
- [ ] Captions correct, including callouts and usernames you keep
