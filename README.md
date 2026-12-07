# agent-skill-readme

A portable agent skill for writing and checking a README that a
first-time user can actually follow: title, description, install,
runnable usage, license, and links that work. It works in Claude Code,
Codex, and Gemini CLI as a skill, and in ChatGPT or Gemini chat as a
pasted playbook.

Most visitors read the README and nothing else. This skill makes the
README answer three questions on the first screen: what is this, how
do I install it, and what does it look like when it works.

## Install

```bash
git clone https://github.com/Gamttae/agent-skill-readme.git
```

Then copy the directory into your agent's skills folder (same `SKILL.md`
format works in all of them):

| Tool | Skills folder |
| --- | --- |
| Claude Code | `~/.claude/skills/readme` |
| Codex | `~/.codex/skills/readme` |
| Gemini CLI | `~/.gemini/skills/readme` |
| ChatGPT / Gemini chat | paste `SKILL.md` into a Custom GPT's or Gem's instructions, or attach it and say "follow this skill" |

`SKILL.md` at the repo root is the skill; `scripts/` holds its tool.

## Usage

No Claude needed — the script is plain Python 3.9+, zero dependencies.

```bash
python scripts/readme_lint.py README.md
python scripts/readme_lint.py --format json README.md
```

It prints a score out of 100 and one line per problem: missing
sections (install, usage, license), a missing or short description,
code fences without a language tag, broken relative links, and install
commands whose packages are not published on PyPI / npm. Exit codes:
`0` clean, `2` problems found, `1` usage error. A package that cannot
be verified because the network is down is reported as UNKNOWN, not a
failure.

## What it catches

- Install commands pointing at packages that were never published —
  the most common README bug.
- Usage examples that were written from memory and do not run.
- Version numbers that disagree with the newest tag.
- Features that exist only in the README, not in the code.
- Broken relative links and untagged code fences.
- READMEs with no description, no install section, or no license.

## Origin

Built from a real review loop: twenty-plus small open-source CLIs
reviewed in a single day, where the README held the most common real
issues — and every one of them was fixable in the README itself.

## Development

Tests need pytest (`pip install pytest`); `python -m unittest` finds
0 tests because the suite is plain test functions, not unittest.TestCase classes.

```bash
python -m pytest          # 14 tests
```

## License

MIT
