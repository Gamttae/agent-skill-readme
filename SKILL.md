---
name: readme
description: "Write and check a README that a first-time user can actually follow: title, description, install, runnable usage, license, and links that work. Works in Claude Code, Codex, and Gemini CLI as a skill, and in ChatGPT or Gemini chat as a pasted playbook. Use when a repo has no README, when the README is out of date, or before publishing a release."
---

# README

The README is the repo's front door. Most visitors read it and nothing
else, so it has to answer three questions in the first screen: what is
this, how do I install it, and what does it look like when it works.

## When to use it

- A repo has no README, or the README is a one-liner.
- A release is about to ship and the README still describes the old
  version.
- A user reports that the install command or an example does not work.

## Structure

In this order:

```markdown
# name

One paragraph: what it does, who it is for, and its one honest
distinguishing fact (no dependencies, fastest at X, works offline).

## Install

The exact commands, copy-pasteable, in the order they must run.

## Usage

One minimal example that actually runs, with the output it produces.

## Examples

One or two realistic cases beyond the minimum, if the tool has them.

## Caveats

What it does not do, honestly. Limits, rough edges, and things the
user will otherwise discover by failing.

## License

MIT / Apache-2.0 / etc. -- one line, matching the LICENSE file.
```

## Rules

- **Install must work from a clean machine.** Every `pip install` /
  `npm install` name has to exist on PyPI / npm. A package that was
  never published is the most common README bug -- check it with the
  linter below, never by memory. `git+https://...` installs are fine
  and are not registry lookups.
- **The usage example must run.** Copy it from a real terminal session,
  not from memory. If it needs a file, say so, and name the file.
- **Version numbers must agree.** The version in the README, the newest
  tag, and `pyproject.toml` / `package.json` all say the same thing.
  If they disagree, fix the README or cut a release -- do not leave
  the disagreement in place.
- **Features listed must exist in the code.** A feature that lives only
  in the README is a documentation bug. Check each one with grep.
- **Links must resolve.** Relative links point at files that exist in
  the repo. External links point at pages that load.
- **Code fences get a language tag.** ```` ```bash ````, ```` ```python ````,
  never a bare ```` ``` ````.
- **Caveats are a feature, not a confession.** A README that names its
  limits is trusted more than one that hides them. One honest paragraph
  beats a paragraph of superlatives.
- **Keep it short.** If the README needs more than a screen or two,
  move the detail into `docs/` and link to it.

## Workflow

### 1. Draft

Write the README from the structure above, in the user's language.
Start from the code, not from the previous README: read the entry
point, the CLI flags, and one real run before writing the usage
example.

### 2. Lint

```bash
python scripts/readme_lint.py README.md
```

The linter checks required sections (install, usage, license), a
description under the title, language-tagged fences, relative links,
and install commands against PyPI / npm. It prints a score out of
100 and one line per problem. Exit codes: `0` clean, `2` problems,
`1` usage error. A package that cannot be verified because the
network is down is reported as such -- it is not a failure.

### 3. Fix what it finds, then re-lint

Fix every problem the linter reports, then run it again until the
score is 100. If a problem cannot be fixed (for example a package
that genuinely is not published yet), fix the README instead: change
the install command to the real one (`pip install git+https://...`)
and say so in the text.

### 4. Verify the example by hand

Run the usage example in a clean directory, exactly as written.
If it fails, the README is wrong -- fix the README, not the user's
machine.

## Scripts

- `scripts/readme_lint.py` -- stdlib-only README linter (sections,
  description, fences, links, registry checks), `--format json`,
  exit `0`/`2`/`1`.

Runs on Python 3.9+ with no dependencies. Tests live in `tests/`
and use pytest.

## Using this skill outside Claude Code

The skill is plain Markdown plus one standalone script, so it works
anywhere:

- **Claude Code:** copy this directory to `~/.claude/skills/readme/`
- **Codex:** copy it to `~/.codex/skills/readme/`
- **Gemini CLI:** copy it to `~/.gemini/skills/readme/`
- **ChatGPT / Gemini chat:** paste this file into a Custom GPT's or a
  Gem's instructions (or attach it and say "follow this skill"), then
  run the script in a terminal.

## Example: the review loop this skill was built from

Twenty-plus small open-source CLIs were reviewed in a single day, and
the README was where the most common real issues lived: install
commands pointing at packages that were never published, version
numbers behind the newest tag, and features that existed only in the
README. Every one of those was a documentation bug, and every one was
fixable in the README itself.
