"""Release validation runs without network access or a GitHub token."""

import importlib.util
import json
from pathlib import Path
from unittest.mock import patch

import pytest

spec = importlib.util.spec_from_file_location(
    "version", Path(__file__).parents[1] / ".github/version.py"
)
version = importlib.util.module_from_spec(spec)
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
        ("0.2.0", False),
        ("0.1.0", False),
        ("0.3.1", False),
    ],
)
def test_bump(value, valid):
    with patch.object(
        version,
        "git",
        side_effect=[json.dumps({"version": value}), '{"version":"0.2.0"}', ""],
    ):
        if valid:
            assert version.validate("base") == "v" + value
        else:
            with pytest.raises(ValueError):
                version.validate("base")


def test_existing_tag():
    for target in ["other", "head"]:
        with patch.object(
            version,
            "git",
            side_effect=[
                '{"version":"0.2.0"}',
                '{"version":"0.1.0"}',
                "v0.2.0",
                target,
                "head",
            ],
        ):
            if target == "head":
                assert version.validate("base") == "v0.2.0"
            else:
                with pytest.raises(ValueError):
                    version.validate("base")
