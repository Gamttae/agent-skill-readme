"""Tests for readme-lint: sections, description, fences, links, installs."""

import json
import subprocess
import sys
import urllib.error
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from readme_lint import check_fences, check_sections, lint  # noqa: E402

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"

GOOD = """# my-tool

A small command-line tool that does one thing well, with no dependencies
at all, so you can install it anywhere and just use it.

## Install

```bash
pip install requests
```

## Usage

```bash
my-tool --help
```

See [the guide](docs/guide.md) for more.

## License

MIT
"""


def write(tmp_path, name, content):
    path = tmp_path / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content)
    return path


def _fake_response(status):
    response = mock.MagicMock()
    response.status = status
    response.__enter__.return_value = response
    return response


def test_good_readme_scores_100(tmp_path):
    write(tmp_path, "docs/guide.md", "# Guide\n")
    readme = write(tmp_path, "README.md", GOOD)
    with mock.patch("urllib.request.urlopen", return_value=_fake_response(200)):
        report = lint(readme)
    assert report["score"] == 100
    assert report["problems"] == []


def test_missing_sections_reported():
    problems = check_sections("# tool\n\nJust a title.\n")
    assert "missing section: install" in problems
    assert "missing section: usage" in problems
    assert "missing section: license" in problems


def test_missing_title_reported():
    problems = check_sections("## Install\n\n## Usage\n\n## License\n")
    assert "missing title (H1)" in problems


def test_section_match_is_case_insensitive():
    assert check_sections("# T\n\n## INSTALLATION\n\n## USAGE\n\n## LICENSE\n") == []


def test_short_description_flagged(tmp_path):
    readme = write(tmp_path, "README.md", "# t\n\nToo short.\n\n## Install\n\n## Usage\n\n## License\n")
    with mock.patch("urllib.request.urlopen", return_value=_fake_response(200)):
        report = lint(readme)
    assert any("description" in p for p in report["problems"])


def test_untagged_fence_flagged():
    problems = check_fences("# t\n\n```\ncode\n```\n")
    assert len(problems) == 1
    assert check_fences("# t\n\n```bash\ncode\n```\n") == []


def test_broken_relative_link_flagged(tmp_path):
    readme = write(tmp_path, "README.md", "# t\n\nSee [x](docs/missing.md).\n")
    with mock.patch("urllib.request.urlopen", return_value=_fake_response(200)):
        report = lint(readme)
    assert "broken relative link: docs/missing.md" in report["problems"]


def test_external_links_ignored(tmp_path):
    readme = write(
        tmp_path, "README.md", "# t\n\nSee [x](https://example.com) and [y](#usage).\n"
    )
    with mock.patch("urllib.request.urlopen", return_value=_fake_response(200)):
        report = lint(readme)
    assert not any("link" in p for p in report["problems"])


def test_unpublished_package_flagged(tmp_path):
    readme = write(tmp_path, "README.md", GOOD.replace("pip install requests", "pip install not-a-real-package-zzz"))
    error = urllib.error.HTTPError("url", 404, "Not Found", {}, None)
    with mock.patch("urllib.request.urlopen", side_effect=error):
        report = lint(readme)
    assert "pip install not-a-real-package-zzz: not published" in report["problems"]


def test_offline_package_is_not_a_failure(tmp_path):
    readme = write(tmp_path, "README.md", GOOD)
    with mock.patch(
        "urllib.request.urlopen", side_effect=urllib.error.URLError("offline")
    ):
        report = lint(readme)
    assert any("could not verify" in p for p in report["problems"])
    assert not any("not published" in p for p in report["problems"])


def test_score_drops_with_problems(tmp_path):
    readme = write(tmp_path, "README.md", "# t\n")
    with mock.patch("urllib.request.urlopen", return_value=_fake_response(200)):
        report = lint(readme)
    assert report["score"] < 100
    assert len(report["problems"]) >= 4


def test_cli_json_output(tmp_path, capsys):
    write(tmp_path, "docs/guide.md", "# Guide\n")
    readme = write(tmp_path, "README.md", GOOD)
    with mock.patch("urllib.request.urlopen", return_value=_fake_response(200)):
        from readme_lint import main

        assert main(["--format", "json", str(readme)]) == 0
    report = json.loads(capsys.readouterr().out)
    assert report["score"] == 100


def test_cli_problems_exit_two(tmp_path):
    readme = write(tmp_path, "README.md", "# t\n")
    result = subprocess.run(
        [sys.executable, str(SCRIPTS / "readme_lint.py"), str(readme)],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 2
    assert "score:" in result.stdout


def test_cli_missing_file_exits_one(tmp_path):
    result = subprocess.run(
        [sys.executable, str(SCRIPTS / "readme_lint.py"), str(tmp_path / "nope.md")],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 1
