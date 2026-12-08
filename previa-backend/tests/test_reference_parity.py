"""The package must reproduce the executable reference spec (reference/previa_reference_rules.py)."""
import contextlib
import io
import runpy
from pathlib import Path

from tests._helpers import result

REF = Path(__file__).resolve().parents[1] / "reference" / "previa_reference_rules.py"


def test_matches_reference_for_every_customer():
    with contextlib.redirect_stdout(io.StringIO()):
        ns = runpy.run_path(str(REF))              # also executes the reference's own acceptance asserts
    ref = ns["d"].set_index("customer_id")
    picks = ns["picks"]
    mine = result().df.set_index("customer_id")
    assert len(ref) == len(mine) == 6500
    for col in ("segment", "action", "priority"):
        assert (ref[col].loc[mine.index] == mine[col]).all(), col
    assert ((ref.LSS.loc[mine.index] - mine.LSS).abs() < 1e-9).all()
    assert ((ref.VDS.loc[mine.index] - mine.VDS).abs() < 1e-9).all()
    for cid, r in mine.iterrows():
        items, cost = picks.get(cid, ([], 0.0))
        assert list(r.options) == list(items) and abs(r.cost - cost) < 1e-9, cid
    assert abs(result().spent - ns["spent"]) < 1e-9 and result().budget == ns["budget"]
