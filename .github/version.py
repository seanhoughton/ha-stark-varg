"""Prepare the integration version in the checkout before tests and publication."""

import json
import re
import subprocess
import sys
from pathlib import Path

from notes import bump, history

MANIFEST = "custom_components/stark_varg/manifest.json"


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def parse(version):
    if not re.fullmatch(r"(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2}", version):
        raise ValueError(f"Expected stable MAJOR.MINOR.PATCH, got {version!r}")
    return tuple(map(int, version.split(".")))


def select(previous, declared, messages):
    major, minor, patch = parse(previous)
    increments = {
        "major": (major + 1, 0, 0),
        "minor": (major, minor + 1, 0),
        "patch": (major, minor, patch + 1),
    }
    current = parse(declared)
    if previous == declared:
        return ".".join(map(str, increments[bump(messages)]))
    if current not in increments.values():
        raise ValueError("Expected a single major, minor or patch increment")
    return declared


def prepare(base):
    manifest = json.loads(git("show", f"HEAD:{MANIFEST}"))
    declared = manifest["version"]
    parse(declared)
    version = declared
    if base != "0" * 40:
        previous = json.loads(git("show", f"{base}:{MANIFEST}"))["version"]
        version = select(previous, declared, history(base))
    if version != declared:
        manifest["version"] = version
        Path(MANIFEST).write_text(
            json.dumps(manifest, indent=2, ensure_ascii=False) + "\n"
        )
    tag = f"v{version}"
    if git("tag", "--list", tag):
        target = git("rev-parse", tag + "^{commit}")
        head = git("rev-parse", "HEAD")
        if target != head:
            # Allow a rerun after the version-only commit was pushed.
            parents = git("show", "-s", "--format=%P", target)
            if (
                parents != head
                or git("diff", "--name-only", "HEAD", target) != MANIFEST
                or git("show", f"{target}:{MANIFEST}")
                != Path(MANIFEST).read_text().strip()
            ):
                raise ValueError(f"{tag} is already in use")
    return tag


if __name__ == "__main__":
    print("tag=" + prepare(sys.argv[1]))
