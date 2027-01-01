# Playbook: Sports and live events

For matches, races, fights, tournaments, and commentary — your own
recordings, your commentary channel, or authorised campaign material.

## Rights first (extra strict here)

Broadcast sport is among the most aggressively rights-managed content
there is. League/federation/broadcaster footage is almost never yours to
clip commercially without a licence or an authorised campaign, and
"short clip + credit" does not change that. Safer sources:

- footage you shot yourself (check venue/league filming rules),
- your own commentary/reaction recorded over material you may use,
- official campaign/licence programmes with written rules,
- public-domain or explicitly licensed archives.

When in doubt, do not post it. See
[`../docs/rights-and-campaigns.md`](../docs/rights-and-campaigns.md).

## What makes a sports clip

- **Decisive moments:** winning score, comeback, record, photo finish —
  include enough build-up that the stakes are obvious.
- **Skill moments:** technique a casual viewer can appreciate in seconds.
- **Commentary moments:** a call that elevates the play; keep commentator
  credit/rights in mind.
- **Human moments:** celebrations, sportsmanship, crowd emotion.
- **Explainers:** tactics/rules breakdowns over your own diagrams or
  licensed stills.

Weak candidates: routine play with no stakes, moments needing the full
match context, anything whose appeal is an injury or a humiliated athlete.

## Planning settings

```bash
python3 scripts/universal_rockstar_clipper.py plan \
  --transcript commentary.srt --wav broadcast-audio.wav \
  --count 5 --duration 35 --min-duration 15 --max-duration 60
```

- Crowd/commentary energy is the strongest signal — pair audio with the
  transcript so a roar + "unbelievable" ranks top.
- Start earlier than the peak: viewers need the score, clock, and stakes.
  Put score/time context in the caption if the frame crops it out.
- End on the reaction/replay beat, not mid-celebration.

## Framing (9:16)

- `blur` fill preserves the scorebug, clock, and wide play.
- `crop` risks losing the ball, off-screen runners, and the scorebug —
  verify the whole clip, not just the first frame.
- Keep captions clear of the scorebug and lower-third graphics.

## Hooks and titles

- State the stakes truthfully: teams, score, minute — only facts you have
  verified from the source.
- No fake "greatest ever / rigged / banned" framing, no betting tips
  dressed as analysis, and follow platform rules on gambling content.
- Athlete names spelled correctly; no impersonation accounts or
  "official" claims you cannot back.

## Review checklist

- [ ] Footage/commentary rights or campaign authorisation confirmed
- [ ] Score/clock/stakes visible or stated in caption
- [ ] Whole play visible in 9:16; scorebug not covered by captions
- [ ] Facts (names, score, record claims) verified
- [ ] No injury mockery, harassment, or misleading edit
