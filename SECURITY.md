# Security Policy

## Scope

Universal Rockstar Clipper is an offline, standard-library-only Python CLI plus Markdown
docs. It makes no network calls, needs no API keys or credentials, does not
download media, and does not execute the ffmpeg commands it generates —
you review and run those yourself.

## Safe use

- **Review generated commands before running them.** `render.sh` is a plain
  shell script; read it first, especially if file paths came from someone
  else. Paths are shell-quoted by the generator, but your review is the
  real control.
- **Treat transcripts/plans as untrusted input.** They are parsed as data
  (CSV/SRT/VTT/TXT/JSON) and never evaluated as code. If you feed a plan
  JSON from an untrusted source into the `ffmpeg` subcommand, inspect the
  resulting commands before running them.
- **Keep credentials out of this repo.** No tokens, cookies, session files,
  or platform logins belong here or in clip plans. If you automate
  uploading elsewhere, use that platform's official auth flow and keep
  secrets in its secure storage — never in Markdown, JSON plans, or git.
- **Rights are a safety issue too.** Clipping without rights/permission or
  breaking campaign rules can get accounts struck or removed. See
  [`docs/rights-and-campaigns.md`](docs/rights-and-campaigns.md).

## Reporting a vulnerability

If you find a security issue (for example, a crafted transcript or plan
file that makes the CLI write outside the requested output path, or
generate a command that does more than render a clip), please open a
GitHub issue on this repository with:

- what input triggers it (a minimal sample file if possible),
- the command you ran,
- what happened vs. what you expected.

Please do not include real credentials, private transcripts, or other
people's content in a report. Fixes land with a regression test.

## Supported versions

The latest release on the default branch is supported. There are no
backports; update by pulling the newest version.
