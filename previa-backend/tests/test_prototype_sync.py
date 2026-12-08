"""If the prototype HTML is present, its embedded DATA must equal the engine output (detects UI drift)."""
import json
import os
from pathlib import Path

from previa.export import prototype_records
from tests._helpers import result

ROOT = Path(__file__).resolve().parents[1]
CANDIDATES = [os.environ.get("PREVIA_HTML", ""), ROOT / "index.html", ROOT / "docs" / "index.html",
              ROOT.parent / "prototype" / "index.html", ROOT.parent / "index.html"]


def _find():
    for c in CANDIDATES:
        if c and Path(c).is_file():
            return Path(c)
    return None


def test_embedded_data_matches_engine():
    html = _find()
    if html is None:
        import pytest
        pytest.skip("prototype HTML not found (set PREVIA_HTML or place index.html in the repo root)")
    s = html.read_text(encoding="utf-8")
    start = s.index("const DATA=") + len("const DATA=")
    embedded, _ = json.JSONDecoder().raw_decode(s[start:])
    assert embedded == prototype_records(result())
