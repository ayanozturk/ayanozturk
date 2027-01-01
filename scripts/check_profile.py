"""Check the small, deliberately simple profile Markdown document."""
import re
from pathlib import Path

README = Path(__file__).resolve().parents[1] / "README.md"
SECTIONS = {
    "## Open-source projects": {
        "Tusk": ("https://github.com/ayanozturk/tusk", ()),
        "PHP Strom": ("https://github.com/ayanozturk/vscode-php-strom", ()),
        "PHPUnit Runner": ("https://github.com/ayanozturk/vscode-phpunit-runner", ()),
    },
    "## Side projects": {
        "My Fridge": (
            "https://ayanozturk.com/my-fridge/",
            (("Android on Google Play",
              "https://play.google.com/store/apps/details?id=com.collectionsapp&hl=en_GB"),),
        ),
        "SimbaHR": ("https://simbahr.com/", ()),
        "Last Done": ("https://play.google.com/apps/testing/com.ayan.lastdone", ()),
    },
}
LINK = re.compile(r"\[([^\[\]\n]+)\]\((https://[^\s()]+)\)")
PROJECT_LINE = re.compile(r"- " + LINK.pattern + r" — ([^\n]+)")


def plain_text(text: str) -> bool:
    return not re.search(r"[\[\]<>]|https?://|www\.", text, re.IGNORECASE)


def validate(raw: bytes) -> None:
    text = raw.decode("utf-8")
    if not text.strip() or not text.endswith("\n") or "\r" in text or "\x00" in text:
        raise ValueError("README must be nonempty UTF-8 with LF line endings.")
    lines = text.splitlines()
    if not lines[0].startswith("# ") or not lines[0][2:].strip():
        raise ValueError("README must start with a title.")
    if any(line != line.rstrip() or "\t" in line for line in lines):
        raise ValueError("README contains trailing whitespace or tabs.")
    headings = [line for line in lines if line.startswith("## ")]
    if headings != list(SECTIONS):
        raise ValueError("README must contain each project section exactly once, in order.")
    indices = [lines.index(heading) for heading in headings] + [len(lines)]
    intro = lines[:indices[0]]
    if not any(line.strip() and not line.startswith("#") for line in intro[1:]):
        raise ValueError("README must include an introduction.")
    if any(not plain_text(line) for line in intro):
        raise ValueError("Keep the introduction to plain Markdown text.")
    for i, section in enumerate(headings):
        projects = {}
        for line in lines[indices[i] + 1:indices[i + 1]]:
            if not line:
                continue
            match = PROJECT_LINE.fullmatch(line)
            if not match or match[1] in projects:
                raise ValueError("Each project needs a unique Markdown link and description.")
            description = LINK.sub("", match[3]).strip()
            if not any(character.isalpha() for character in description) or not plain_text(description):
                raise ValueError("Each project needs plain descriptive text and valid links.")
            projects[match[1]] = (match[2], tuple(LINK.findall(match[3])))
        if projects != SECTIONS[section]:
            raise ValueError("Project links must match the verified public project targets.")


if __name__ == "__main__":
    validate(README.read_bytes())
    print("Profile Markdown and verified project link targets passed.")
