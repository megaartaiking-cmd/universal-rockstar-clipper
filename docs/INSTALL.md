# Installing Universal Rockstar Clipper in your AI agent

Universal Rockstar Clipper has three layers, and you only need the ones your agent supports:

1. **The skill** — [`SKILL.md`](../SKILL.md): the workflow, rights rules, and
   output contract. Any agent that can read a Markdown file can use it.
2. **The CLI** — [`scripts/universal_rockstar_clipper.py`](../scripts/universal_rockstar_clipper.py):
   Python 3.9+ standard library only. No `pip install`, no API keys.
3. **The playbooks** — [`playbooks/`](../playbooks/): per-category guidance.

## Get the repo

```bash
git clone https://github.com/megaartaiking-cmd/universal-rockstar-clipper.git
cd universal-rockstar-clipper
python3 scripts/universal_rockstar_clipper.py --help
python3 -m unittest discover -s tests   # optional sanity check
```

`ffmpeg` is only needed later, if you want to render the generated
commands. Planning works without it.

## Claude (Claude Code / Claude with skills)

- **Claude Code:** clone the repo into (or beside) your project, then ask:
  "Read `universal-rockstar-clipper/SKILL.md` and use Universal Rockstar Clipper to plan clips from
  `captions.srt`." Claude Code will run the CLI with its shell tool.
  To make it a reusable skill, copy the repo (or symlink it) into your
  skills directory so `SKILL.md` is discovered by its frontmatter
  (`name: universal-rockstar-clipper`).
- **Claude chat / Projects:** upload `SKILL.md` (and the relevant playbook)
  to the project knowledge, paste or upload your timestamped transcript,
  and ask for a ranked clip plan in the SKILL.md output format. Without a
  shell, Claude scores and plans manually — see
  [`capabilities.md`](capabilities.md) for that fallback.

## ChatGPT (ChatGPT / Codex)

- **Codex / coding agents with a shell:** clone the repo into the workspace.
  Codex reads [`AGENTS.md`](../AGENTS.md) for repo work; for clipping tasks,
  point it at `SKILL.md`: "Follow `universal-rockstar-clipper/SKILL.md`; plan 5 clips from
  this transcript and run the CLI."
- **ChatGPT chat:** attach `SKILL.md` plus your transcript file and ask for
  the clip plan. If your ChatGPT can run Python (code interpreter), also
  attach `scripts/universal_rockstar_clipper.py` and ask it to run the `plan` command;
  otherwise it will plan from the transcript text alone.

## Cursor

Clone the repo into your workspace (or add it as a folder). Cursor picks up
`AGENTS.md` for repo conventions. For a clipping task, reference the skill
in chat: "@SKILL.md use Universal Rockstar Clipper on @captions.srt, plan 5 clips, run the
CLI in the terminal." Review the generated `plan.md` before rendering.

## Hermes

Add the repo to the workspace Hermes can read, and register `SKILL.md` as a
skill/document Hermes loads for clipping requests (name: `universal-rockstar-clipper`).
If Hermes has shell access, it runs the CLI directly; if it is chat-only,
it follows the transcript-only fallback in `capabilities.md`. Either way,
keep the rights check in SKILL.md as a hard gate before publishing.

## OpenClaw

Place the repo where OpenClaw loads skills from (or point its skill loader
at this folder) so `SKILL.md`'s frontmatter registers `universal-rockstar-clipper`. With
shell access OpenClaw runs `scripts/universal_rockstar_clipper.py` and can render with
ffmpeg; without it, use the manual-planning fallback. Do not give any
agent your platform passwords for uploading — use official auth flows and
approve each publish yourself.

## Gemini (Gemini CLI / Gemini chat)

- **Gemini CLI:** clone the repo into the working directory and ask:
  "Read `universal-rockstar-clipper/SKILL.md` and plan clips from `captions.srt` using the
  CLI." It will use its shell tool to run Python.
- **Gemini chat / Gems:** paste or upload `SKILL.md` as the Gem's
  instructions (trim the CLI reference if you have no code execution),
  then supply timestamped transcripts per request.

## Generic / any other agent

If your agent can do any one of these, it can use Universal Rockstar Clipper:

| Agent capability | How to use Universal Rockstar Clipper |
|---|---|
| Reads files + runs shell | Full workflow: skill + CLI + ffmpeg render |
| Reads files, no shell | Skill + playbooks; agent scores/plans from transcript text, you run the CLI/ffmpeg |
| Chat only | Paste `SKILL.md` + a timestamped transcript; get a ranked plan back |
| Runs Python, no file access | Paste `scripts/universal_rockstar_clipper.py` and your transcript; ask it to run `plan` |

Minimum viable setup for a brand-new agent:

1. Give it `SKILL.md` (the rules and workflow).
2. Give it the relevant playbook from `playbooks/`.
3. Give it a timestamped transcript of material you have rights to.
4. Ask for the output contract in SKILL.md: ranked moments, clip plan,
   rights basis, and what it could not verify.

## Verify your install

```bash
python3 scripts/universal_rockstar_clipper.py plan \
  --transcript examples/sample-transcript.csv \
  --energy examples/sample-energy.csv \
  --count 3 --source demo.mp4 --source-duration 600
```

You should see a Markdown clip plan with 3 clips, hooks, and the rights
reminder. If that works, your agent can do the same with your real
transcript.
