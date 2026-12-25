"""A10.5 fallback: two full A4.6 runs, separate caches, compare F1 <=0.5pts."""

import hashlib
import importlib.util
import json
import shutil
from pathlib import Path

REPO = Path(r"A:\HDD\Work\VS Code - Python\GitHub\Project-9-DocMind-Eval")
spec = importlib.util.spec_from_file_location("a9", REPO / "scripts/run_a9_a46.py")
a9 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(a9)


def make_cached(run):
    cache_path = Path(rf"B:\p9\a46_fallback_run{run}_cache.jsonl")
    cache = {}
    if cache_path.exists():
        for r in a9.load(cache_path):
            cache[r["key"]] = r

    def gen_cached(model, prompt, tag):
        k = hashlib.sha256(
            (
                f"run{run}|" + model + "|" + prompt + "|" + json.dumps(a9.OPTS, sort_keys=True)
            ).encode()
        ).hexdigest()
        if k in cache:
            return cache[k]["answer"]
        resp = a9.gen(model, prompt)
        row = {
            "key": k,
            "run": run,
            "model": model,
            "tag": tag,
            "prompt_sha256": hashlib.sha256(prompt.encode()).hexdigest(),
            "options": a9.OPTS,
            "answer": resp.get("response", ""),
            "prompt_eval_count": resp.get("prompt_eval_count"),
        }
        with cache_path.open("a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
            f.flush()
        cache[k] = row
        return row["answer"]

    return gen_cached


summaries = {}
for run in (1, 2):
    a9.gen_cached = make_cached(run)
    print(f"FALLBACK RUN {run} START", flush=True)
    a9.stage_a46()
    s = json.loads((REPO / "reports/A4-6-summary.json").read_text(encoding="utf-8"))
    summaries[run] = s
    shutil.copy(REPO / "reports/A4-6-summary.json", REPO / f"reports/A4-6-summary-run{run}.json")
    shutil.copy(
        REPO / "evaluation/results/generations_a4_6.jsonl",
        REPO / f"evaluation/results/generations_a4_6_run{run}.jsonl",
    )
    print(f"FALLBACK RUN {run} DONE", flush=True)

out = {
    "gate": "replaced after failure (A10.5)",
    "probe1": "11/20",
    "probe2": "10/20",
    "config": "NUM_PARALLEL=1 flash=1 KV=q8_0 (A4.4 server config), separate run caches",
    "arms": {},
}
for arm in ("base", "qwen", "ft"):
    f1s = []
    for run in (1, 2):
        v = summaries[run]["arms"][arm]["mapped"]["Answer F1"]
        f1s.append(v * 100 if v <= 1 else v)
    diff = abs(f1s[0] - f1s[1])
    out["arms"][arm] = {
        "f1_run1": f1s[0],
        "f1_run2": f1s[1],
        "diff_points": diff,
        "reported": diff <= 0.5,
        "run1": summaries[1]["arms"][arm],
        "run2": summaries[2]["arms"][arm],
    }
    print("FALLBACK ARM", arm, f1s, "diff", diff, "reported", diff <= 0.5, flush=True)
out["disclosure"] = summaries[1].get("disclosure", "")
(REPO / "reports/A4-6-summary.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
lines = [
    "# A4.6 per-paper calibration (secondary) — gate replaced after failure (A10.5)",
    "",
    (
        "Determinism gate failed: probe1 11/20, probe2 10/20 (bar 19/20). "
        "Two full runs per arm; arm reported only if Answer F1 differs <=0.5 points."
    ),
    "",
    out["disclosure"],
    "",
]
for arm, a in out["arms"].items():
    if a["reported"]:
        m = a["run1"]["mapped"]
        lines.append(
            f"- {arm}: Answer F1 run1 {a['f1_run1']:.2f} run2 {a['f1_run2']:.2f} "
            f"diff {a['diff_points']:.3f}pts REPORTED; by type "
            + json.dumps({k: round(v, 4) for k, v in m["Answer F1 by type"].items()})
            + f"; Evidence F1 {m['Evidence F1']:.4f}"
        )
    else:
        lines.append(
            f"- {arm}: Answer F1 run1 {a['f1_run1']:.2f} run2 {a['f1_run2']:.2f} "
            f"diff {a['diff_points']:.3f}pts NOT REPORTED (>0.5)"
        )
(REPO / "reports/A4-6-perpaper.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("FALLBACK DONE", flush=True)
