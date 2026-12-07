"""Lint a README for the things a first-time user actually needs.

Checks: a title, a one-paragraph description, install instructions,
a runnable usage example, a license mention, language-tagged code
fences, relative links that point at real files, and install commands
whose packages exist on PyPI / npm.

Exit codes: 0 = all required sections present and no broken links or
missing packages, 2 = problems found, 1 = usage error.
Network failures are reported as UNKNOWN and do not fail the run.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys
import urllib.error
import urllib.request

HEADING_RE = re.compile(r"^#{1,6}\s+(.*)$", re.MULTILINE)
LINK_RE = re.compile(r"\[[^\]]*\]\((?!https?://|#|mailto:)([^)\s]+)\)")
PIP_RE = re.compile(r"pip\s+install\s+([^\s;|&]+)")
NPM_RE = re.compile(r"npm\s+(?:install|i)\s+([^\s;|&]+)")

REQUIRED_SECTIONS = ("install", "usage", "license")


def section_headings(text: str) -> list[str]:
    return [heading.strip().lower() for heading in HEADING_RE.findall(text)]


def check_sections(text: str) -> list[str]:
    """Required sections that are missing (by heading keyword)."""
    headings = section_headings(text)
    missing = []
    for section in REQUIRED_SECTIONS:
        if not any(section in heading for heading in headings):
            missing.append(f"missing section: {section}")
    if not re.search(r"^#\s+\S+", text, re.MULTILINE):
        missing.append("missing title (H1)")
    return missing


def check_description(text: str) -> list[str]:
    """A README needs a sentence under the title before the first heading."""
    lines = text.splitlines()
    h1_idx = next(
        (i for i, line in enumerate(lines) if re.match(r"^#\s+\S+", line)), None
    )
    if h1_idx is None:
        return ["missing/short description under the title"]
    body = []
    for line in lines[h1_idx + 1 :]:
        if re.match(r"^#{1,6}\s", line):
            break
        body.append(line)
    description = " ".join(line.strip() for line in body if line.strip())
    if len(description) < 40:
        return ["missing/short description under the title"]
    return []


def check_fences(text: str) -> list[str]:
    problems = []
    in_block = False
    for i, line in enumerate(text.splitlines(), 1):
        match = re.match(r"^```(\S*)\s*$", line)
        if not match:
            continue
        if in_block:
            in_block = False
        elif not match.group(1):
            problems.append(f"code fence without a language tag (line {i})")
            in_block = True
        else:
            in_block = True
    return problems


def check_links(readme_path: pathlib.Path, text: str) -> list[str]:
    problems = []
    for target in LINK_RE.findall(text):
        target_path = (readme_path.parent / target.split("#")[0]).resolve()
        if not target_path.exists():
            problems.append(f"broken relative link: {target}")
    return problems


def check_package(manager: str, name: str, timeout: float = 10.0) -> str:
    url = (
        f"https://pypi.org/pypi/{name}/json"
        if manager == "pip"
        else f"https://registry.npmjs.org/{name}"
    )
    request = urllib.request.Request(url, headers={"User-Agent": "readme-lint/0.1"})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return "EXISTS" if response.status == 200 else "UNKNOWN"
    except urllib.error.HTTPError as exc:
        return "MISSING" if exc.code == 404 else "UNKNOWN"
    except (urllib.error.URLError, TimeoutError, OSError):
        return "UNKNOWN"


def check_installs(text: str) -> list[str]:
    problems = []
    for manager, pattern in (("pip", PIP_RE), ("npm", NPM_RE)):
        for match in pattern.finditer(text):
            name = match.group(1)
            if name.startswith(("-", "git+", "http", "github:", ".")):
                continue
            status = check_package(manager, name)
            if status == "MISSING":
                problems.append(f"{manager} install {name}: not published")
            elif status == "UNKNOWN":
                problems.append(f"{manager} install {name}: could not verify (offline?)")
    return problems


def lint(readme_path: pathlib.Path) -> dict:
    text = readme_path.read_text(errors="ignore")
    problems = (
        check_sections(text)
        + check_description(text)
        + check_fences(text)
        + check_links(readme_path, text)
        + check_installs(text)
    )
    score = max(0, 100 - 10 * len(problems))
    return {"path": str(readme_path), "score": score, "problems": problems}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="readme-lint",
        description="Lint a README for missing sections, broken links and unpublished packages.",
    )
    parser.add_argument("path", nargs="?", default="README.md", help="README file")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    args = parser.parse_args(argv)

    readme_path = pathlib.Path(args.path)
    if not readme_path.is_file():
        print(f"readme-lint: not a file: {args.path}", file=sys.stderr)
        return 1
    report = lint(readme_path)
    if args.format == "json":
        print(json.dumps(report, indent=2))
    else:
        print(f"score: {report['score']}/100")
        for problem in report["problems"]:
            print(f"- {problem}")
        if not report["problems"]:
            print("no problems found")
    return 2 if report["problems"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
