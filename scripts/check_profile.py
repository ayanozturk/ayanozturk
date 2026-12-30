"""Check the small, deliberately simple profile Markdown document."""
import re
from pathlib import Path

README = Path(__file__).resolve().parents[1] / "README.md"
PROJECTS = {
    "Tusk": "https://github.com/ayanozturk/tusk",
    "PHP Strom": "https://github.com/ayanozturk/vscode-php-strom",
    "PHPUnit Runner": "https://github.com/ayanozturk/vscode-phpunit-runner",
}
PROJECT_LINE = re.compile(r"- \[([^\[\]\n]+)\]\((https://[^\s()]+)\) — ([^\n]+)")


def validate(raw: bytes) -> None:
    text = raw.decode("utf-8")
    if not text.strip() or not text.endswith("\n") or "\r" in text or "\x00" in text:
        raise ValueError("README must be nonempty UTF-8 with LF line endings.")
    lines = text.splitlines()
    if not lines[0].startswith("# ") or not lines[0][2:].strip():
        raise ValueError("README must start with a title.")
    if any(line != line.rstrip() or "\t" in line for line in lines):
        raise ValueError("README contains trailing whitespace or tabs.")
    if lines.count("## Open-source projects") != 1:
        raise ValueError("README must contain one open-source projects section.")
    index = lines.index("## Open-source projects")
    if not any(line.strip() and not line.startswith("#") for line in lines[1:index]):
        raise ValueError("README must include an introduction.")
    links = {}
    for line in lines[index + 1:]:
        if not line:
            continue
        match = PROJECT_LINE.fullmatch(line)
        if not match or match[1] in links or not match[3].strip():
            raise ValueError("Each project needs a unique Markdown link and description.")
        links[match[1]] = match[2]
    if links != PROJECTS:
        raise ValueError("Project links must match the verified public repositories.")
    if any("[" in line or "]" in line for line in lines[:index]):
        raise ValueError("Keep the introduction to plain Markdown text.")


if __name__ == "__main__":
    validate(README.read_bytes())
    print("Profile Markdown and verified project link targets passed.")
