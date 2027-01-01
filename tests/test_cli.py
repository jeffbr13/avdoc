import json
import subprocess
import sys
import tomllib
from pathlib import Path

from avdoc.__main__ import avdoc

PYPROJECT = Path(__file__).parent.parent / "pyproject.toml"


def test_output():
    result = avdoc(avsc=Path("tests/example.avsc"))
    assert result.startswith("<!DOCTYPE html>")


def test_cli_version_matches_pyproject():
    expected = tomllib.loads(PYPROJECT.read_text())["project"]["version"]
    result = subprocess.run(
        [sys.executable, "-m", "avdoc", "--version"],
        capture_output=True,
        text=True,
        check=True,
    )
    assert result.stdout.strip() == expected


def test_short_doc_links(tmp_path):
    schema = {
        "type": "record",
        "name": "MyRecord",
        "doc": "See <#MyRecord.value>. Keep `<#literal>` and [<#label>](#other).",
        "fields": [{"name": "value", "type": "string", "doc": "Back to <#MyRecord>."}],
    }
    path = tmp_path / "record.avsc"
    path.write_text(json.dumps(schema), encoding="utf-8")

    result = avdoc(avsc=path)

    assert 'See <a href="#MyRecord.value">MyRecord.value</a>.' in result
    assert 'Back to <a href="#MyRecord">MyRecord</a>.' in result
    assert "<code>&lt;#literal&gt;</code>" in result
    assert '<a href="#other">&lt;#label&gt;</a>' in result
