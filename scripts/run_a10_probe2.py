"""A10 probe2: flash off, KV f16, same 20 gate prompts, no dummy."""

import importlib.util
import json
from pathlib import Path

REPO = Path(r"A:\HDD\Work\VS Code - Python\GitHub\Project-9-DocMind-Eval")
spec = importlib.util.spec_from_file_location("a9", REPO / "scripts/run_a9_a46.py")
a9 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(a9)
jobs = a9.a44_jobs()[:20]
ident = 0
rows = []
for i, j in enumerate(jobs):
    a = a9.gen(a9.BASE, j["prompt"]).get("response", "")
    b = a9.gen(a9.BASE, j["prompt"]).get("response", "")
    ident += a == b
    rows.append({"i": i, "identical": a == b, "len_a": len(a), "len_b": len(b)})
    print("PROBE2", i + 1, "/20 identical_so_far", ident, flush=True)
out = {
    "probe": 2,
    "identical": ident,
    "n": 20,
    "pass": ident >= 19,
    "config": "NUM_PARALLEL=1, flash_attention=0, KV f16, weights q8_0, E5 settings unrecorded",
    "rows": rows,
}
(REPO / "reports/A10-probe2.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print("PROBE2 RESULT", ident, "/20 pass", ident >= 19, flush=True)
