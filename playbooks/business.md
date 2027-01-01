# Playbook: Business, education, and creator content

For lessons, tutorials, webinars, product demos, founder talks, coaching
calls (with consent), and your own educational or business channel.

## Rights first

- Your content: check employer/client ownership, co-presenter consent,
  stock media/music licences, and customer data on screen.
- Client/customer calls: explicit consent before any clip is published;
  redact names, numbers, and screens that identify them.
- Other people's courses/talks: permission or licence only — summarising
  in your own words is different from clipping their recording.

## What makes a business/education clip

- **One teachable idea:** a framework, rule, or step viewers can apply
  today. The "save this" clip.
- **Mistake → fix:** the common error and the correction, with an example.
- **Demo payoff:** the before/after or the moment the product/workflow
  visibly works.
- **Story with a number:** a real result with honest context (timeframe,
  starting point, what it cost). Specific beats hype.
- **Objection answer:** a crisp reply to the question every buyer asks.

Weak candidates: agenda/intro slides, jargon without an example, claims
that need a disclaimer the clip omits, screen recordings where the key
text is unreadable at phone size.

## Planning settings

```bash
python3 scripts/universal_rockstar_clipper.py plan \
  --transcript lesson.srt --energy lesson-energy.csv \
  --count 5 --duration 50 --min-duration 25 --max-duration 75
```

- Insight/tension/number signals matter more than loudness here; a calm,
  dense explanation can outrank a loud aside after your editorial review.
- Prefer clips that end with the takeaway sentence; trim trailing
  "so yeah, anyway" with the boundary nudge.
- Series thinking: plan clips that each stand alone but point to the full
  lesson/video in the caption — without withholding the actual answer as
  clickbait.

## Framing (9:16)

- Talking head: `crop` with caption space; slides/screen: `blur` or `fit`
  so text stays readable, or re-record the demo segment vertically.
- Check every number/label at phone size before publishing.
- Brand captions consistently (font, colours, logo you own).

## Hooks, claims, and compliance

- Hooks promise exactly what the clip teaches: "The 3-line email I send
  every Monday" must show the email.
- Earnings/results claims need honest context and any disclosure your
  platform/jurisdiction requires. No guaranteed-income language, ever.
- Sponsored/affiliate content gets the required disclosure in the clip
  and caption, not buried in hashtags.
- Testimonials: real, consented, unedited in meaning.

## Review checklist

- [ ] Ownership/consent/redactions confirmed
- [ ] One idea, applied example, takeaway lands before the end
- [ ] Numbers and claims verified; disclosures present
- [ ] On-screen text readable at phone size
- [ ] Caption links the full resource without clickbait withholding
