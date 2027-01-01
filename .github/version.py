"""Validate an explicit stable SemVer bump before tagging the exact merge SHA."""

import json
import re
import subprocess
import sys

MANIFEST = "custom_components/stark_varg/manifest.json"


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def parse(version):
    if not re.fullmatch(r"(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2}", version):
        raise ValueError(f"Expected stable MAJOR.MINOR.PATCH, got {version!r}")
    return tuple(map(int, version.split(".")))


def validate(base):
    version = json.loads(git("show", f"HEAD:{MANIFEST}"))["version"]
    current = parse(version)
    if base != "0" * 40:
        previous = parse(json.loads(git("show", f"{base}:{MANIFEST}"))["version"])
        major, minor, patch = previous
        if current not in {
            (major + 1, 0, 0),
            (major, minor + 1, 0),
            (major, minor, patch + 1),
        }:
            raise ValueError(
                f"Bump {MANIFEST} by one major, minor or patch version before merging"
            )
    tag = f"v{version}"
    if git("tag", "--list", tag) and git("rev-parse", tag + "^{commit}") != git(
        "rev-parse", "HEAD"
    ):
        raise ValueError(f"{tag} is already in use")
    return tag


if __name__ == "__main__":
    print("tag=" + validate(sys.argv[1]))
