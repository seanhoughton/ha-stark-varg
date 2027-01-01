"""Build release notes and select a SemVer increment from Git history."""

import re
import subprocess
import sys
from pathlib import Path


def history(base):
    revision = "HEAD" if base == "0" * 40 else f"{base}..HEAD"
    log = subprocess.check_output(
        ["git", "log", "--reverse", "--no-merges", "--format=%B%x00", revision],
        text=True,
    )
    return [message.strip() for message in log.split("\0") if message.strip()]


def category(message):
    title = message.splitlines()[0]
    if re.match(r"^[\w-]+(?:\([^)]+\))?!:", title) or re.search(
        r"^BREAKING[ -]CHANGE:", message, re.MULTILINE
    ):
        return "Breaking changes"
    if re.match(r"^feat(?:\([^)]+\))?:", title):
        return "Features"
    if re.match(r"^fix(?:\([^)]+\))?:", title):
        return "Fixes"
    return "Other changes"


def bump(messages):
    groups = {category(message) for message in messages}
    if "Breaking changes" in groups:
        return "major"
    return "minor" if "Features" in groups else "patch"


def notes(messages):
    sections = []
    for group in ("Breaking changes", "Features", "Fixes", "Other changes"):
        entries = []
        for message in messages:
            if category(message) != group:
                continue
            title = message.splitlines()[0]
            if re.fullmatch(
                r"chore(?:\(release\))?: (?:prepare )?v?\d+\.\d+\.\d+", title
            ):
                continue
            title = re.sub(r"^\w+(?:\([^)]+\))?!?:\s+", "", title)
            entries.append(f"- {title}")
            if group == "Breaking changes":
                for change in re.findall(
                    r"^BREAKING[ -]CHANGE: (.+)$", message, re.MULTILINE
                ):
                    entries.append(f"  - {change}")
        if entries:
            sections.append(f"## {group}\n\n" + "\n".join(entries))
    return "\n\n".join(sections) or "Maintenance release."


if __name__ == "__main__":
    Path(sys.argv[2]).write_text(notes(history(sys.argv[1])) + "\n")
