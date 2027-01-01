"""Release validation runs without network access or a GitHub token."""

import importlib.util
import sys
from pathlib import Path
from unittest.mock import patch

import pytest

spec = importlib.util.spec_from_file_location(
    "version", Path(__file__).parents[1] / ".github/version.py"
)
version = importlib.util.module_from_spec(spec)
with patch.object(sys, "path", [str(Path(spec.origin).parent), *sys.path]):
    spec.loader.exec_module(version)


@pytest.mark.parametrize(
    "value", ["0.2", "1.02.0", "v1.2.3", "1.2.3-alpha", "1.2.3\ntag=bad"]
)
def test_invalid(value):
    with pytest.raises(ValueError):
        version.parse(value)


@pytest.mark.parametrize(
    "value,valid",
    [
        ("0.2.1", True),
        ("0.3.0", True),
        ("1.0.0", True),
        ("0.2.0", True),
        ("0.1.0", False),
        ("0.3.1", False),
    ],
)
def test_bump(value, valid):
    if valid:
        expected = "0.2.1" if value == "0.2.0" else value
        assert version.select("0.2.0", value, []) == expected
    else:
        with pytest.raises(ValueError):
            version.select("0.2.0", value, [])


def test_automatic():
    for subject, expected in [
        ("feat: charger", "0.3.0"),
        ("fix!: schema", "1.0.0"),
        ("fix: typo", "0.2.1"),
    ]:
        assert version.select("0.2.0", "0.2.0", [subject]) == expected


def test_existing_tag():
    for target in ["other", "head"]:
        with patch.object(
            version,
            "git",
            side_effect=['{"version":"0.2.0"}', "v0.2.0", target, "head", "unrelated"],
        ):
            if target == "head":
                assert version.prepare("0" * 40) == "v0.2.0"
            else:
                with pytest.raises(ValueError):
                    version.prepare("0" * 40)
