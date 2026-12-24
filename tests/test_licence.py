"""The package metadata names the licence of the LICENSE file."""
import tomllib
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="HiveMind-matrix-bridge#63")
def test_the_metadata_names_the_licence_of_the_licence_file():
    text = (ROOT / "LICENSE").read_text()
    assert "Apache License" in text and "Version 2.0" in text
    project = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]
    assert project["license"] == "Apache-2.0"
