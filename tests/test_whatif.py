"""The what-if page must give the same answers as the Python model.

Needs Node.js; skipped if it isn't installed."""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

from costs import Assumptions, hire_savings, raise_cost
from export_whatif import params

DOCS = Path(__file__).resolve().parents[1] / "docs"


def test_params_file_is_current():
    text = (DOCS / "params.js").read_text()
    stored = json.loads(text[text.index("{"):text.rindex("}") + 1])
    assert stored == json.loads(json.dumps(params()))


@pytest.mark.skipif(shutil.which("node") is None, reason="Node.js not installed")
def test_page_model_matches_python():
    x = {"hires": 2, "retention": 0.55, "breakageDrop": 0.5, "wc": 0.11, "leadsPass": True,
         "techsPass": True, "leadRaise": 2.0, "techFloor": 17.0}
    js = (f"const P=require('{(DOCS / 'params.js').as_posix()}');const M=require('{(DOCS / 'model.js').as_posix()}');"
          f"console.log(JSON.stringify(M.whatIf(P,{json.dumps(x)})))")
    page = json.loads(subprocess.run(["node", "-e", js], capture_output=True, text=True, check=True).stdout)
    p = params()
    cover = 0.55 + 0.45 * 0.5
    a = Assumptions()
    hires = hire_savings(40 * cover, 40 * cover, 0.11, a)["total"]
    rc = raise_cost(p["n_leads"], p["tech_wages"], 0.11, a)
    assert page["hires"] == pytest.approx(hires)
    assert page["breakage"] == pytest.approx(p["breakage_per_year"] * 0.5)
    assert page["raises"] == pytest.approx(rc["ongoing"])
    assert page["bonus"] == pytest.approx(rc["lead_bonus_once"])
