# Contributing to Universal Rockstar Clipper

Thanks for helping make clipping work for every agent and every kind of
video — honestly.

## Before you start

- Read [`AGENTS.md`](AGENTS.md) (repo rules) and
  [`docs/rights-and-campaigns.md`](docs/rights-and-campaigns.md).
- Contributions must be your original work. Do not copy code, prompts, or
  playbook text from other clipping tools or repos.
- No features that help clip without rights/permission, bypass access
  controls, repost others' edits, bot engagement, or evade campaign rules.
- No view/earnings promises in code, docs, or examples.

## Development

```bash
git clone https://github.com/megaartaiking-cmd/universal-rockstar-clipper.git
cd universal-rockstar-clipper
python3 -m unittest discover -s tests -v
```

- Python 3.9+, standard library only. No new dependencies.
- New behaviour needs a test; bug fixes need a regression test.
- Keep scoring topic-generic (see AGENTS.md). Niche advice goes in a
  playbook, not the scorer.
- If CLI flags change, update README.md, SKILL.md, and docs/INSTALL.md in
  the same change.
- Examples must be invented or clearly licensed material.

## Pull requests

Keep them focused: one change, tests passing, docs updated. Describe what
changed, why, and how you verified it (test output and/or a sample plan).
