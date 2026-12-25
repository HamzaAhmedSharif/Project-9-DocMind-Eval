"""A10 probe1: dummy cache-reset before every generation, same 20 gate prompts."""

import importlib.util
import json
import urllib.request
from pathlib import Path

REPO = Path(r"A:\HDD\Work\VS Code - Python\GitHub\Project-9-DocMind-Eval")
spec = importlib.util.spec_from_file_location("a9", REPO / "scripts/run_a9_a46.py")
a9 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(a9)
DUMMY_OPTS = {"temperature": 0, "seed": 20261211, "num_predict": 1, "num_ctx": 8192}


def dummy():
    body = json.dumps(
        {
            "model": a9.BASE,
            "prompt": "Reply with OK.",
            "stream": False,
            "think": False,
            "options": DUMMY_OPTS,
        }
    ).encode()
    req = urllib.request.Request(
        "http://localhost:11434/api/generate",
        data=body,
        headers={"Content-Type": "application/json"},
    )
    return json.loads(urllib.request.urlopen(req, timeout=600).read()).get("response", "")


jobs = a9.a44_jobs()[:20]
ident = 0
rows = []
for i, j in enumerate(jobs):
    dummy()
    a = a9.gen(a9.BASE, j["prompt"]).get("response", "")
    dummy()
    b = a9.gen(a9.BASE, j["prompt"]).get("response", "")
    ident += a == b
    rows.append({"i": i, "identical": a == b, "len_a": len(a), "len_b": len(b)})
    print("PROBE1", i + 1, "/20 identical_so_far", ident, flush=True)
out = {
    "probe": 1,
    "identical": ident,
    "n": 20,
    "pass": ident >= 19,
    "config": "NUM_PARALLEL=1 explicit, dummy before every generation, flash=1 kv=q8_0 unchanged",
    "rows": rows,
}
(REPO / "reports/A10-probe1.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print("PROBE1 RESULT", ident, "/20 pass", ident >= 19, flush=True)
