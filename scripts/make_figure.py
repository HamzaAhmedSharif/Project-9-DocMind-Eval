"""Generate docs/figure-ladder.svg + docs/figure-qasper.svg.

Deterministic, no dependencies, Okabe-Ito colorblind-safe palette.
Numbers are sealed results, hardcoded with sources:
HOLD reports/E2..E5 summaries (85 facts); QASPER
reports/S1-qasper-summary.json (bearing recall@10, question-unit).
"""

from pathlib import Path

RUNGS = ["R0 dense", "R1 +rerank*", "R2 +hybrid", "R3 +aligned chunks"]
PRESENCE = [71, 76, 82, 82]
BEARING = [53, 62, 71, 77]
ANSWERED_FT = [58, 58, 63, 63]
TOTAL = 85
Q_BEARING = [0.106, 0.131, 0.172, 0.216]
# Okabe-Ito
BLUE, GREEN, ORANGE, VERMILION = "#0072B2", "#009E73", "#E69F00", "#D55E00"
W, H = 920, 380
LEFT, TOP, PW, PH = 70, 50, 380, 260
LEFT2 = 540


def series(values, left, color, label, ly, total, fmt="{:g}"):
    pts = " ".join(
        f"{left + i * PW / 3:.1f},{TOP + PH - v / total * PH:.1f}" for i, v in enumerate(values)
    )
    dots = "".join(
        f'<circle cx="{left + i * PW / 3:.1f}" '
        f'cy="{TOP + PH - v / total * PH:.1f}" r="4" fill="{color}"/>'
        f'<text x="{left + i * PW / 3:.1f}" '
        f'y="{TOP + PH - v / total * PH - 10:.1f}" font-size="12" '
        f'text-anchor="middle" fill="{color}">{fmt.format(v)}</text>'
        for i, v in enumerate(values)
    )
    return (
        f'<polyline points="{pts}" fill="none" stroke="{color}" '
        f'stroke-width="2.5"/>{dots}'
        f'<text x="{left}" y="{ly}" font-size="13" fill="{color}">'
        f"{label}</text>"
    )


def axes(left, title, total, fmt="{:g}"):
    out = [f'<text x="{left}" y="30" font-size="15" font-weight="bold">{title}</text>']
    for frac in (0, 0.5, 1.0):
        y = TOP + PH - frac * PH
        out.append(
            f'<line x1="{left}" y1="{y}" x2="{left + PW}" y2="{y}" stroke="#ccc"/>'
            f'<text x="{left - 8}" y="{y + 4}" font-size="11" '
            f'text-anchor="end">{fmt.format(frac * total)}</text>'
        )
    for i, r in enumerate(RUNGS):
        out.append(
            f'<text x="{left + i * PW / 3:.1f}" y="{TOP + PH + 22}" '
            f'font-size="11" text-anchor="middle">{r}</text>'
        )
    return "".join(out)


gaps = [p - b for p, b in zip(PRESENCE, BEARING)]
bars = ""
for i, g in enumerate(gaps):
    x = LEFT2 + i * PW / 3 - 26
    h = g / TOTAL * PH
    bars += (
        f'<rect x="{x:.1f}" y="{TOP + PH - h:.1f}" width="52" '
        f'height="{h:.1f}" fill="{VERMILION}"/>'
        f'<text x="{x + 26:.1f}" y="{TOP + PH - h - 8:.1f}" '
        f'font-size="12" text-anchor="middle" fill="{VERMILION}">'
        f"{g} ({g / TOTAL:.3f})</text>"
    )

svg = (
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
    f'font-family="sans-serif" fill="#222">'
    f'<rect width="{W}" height="{H}" fill="white"/>'
    + axes(LEFT, "Facts present, bearing, answered (of 85)", TOTAL)
    + series(PRESENCE, LEFT, BLUE, "presence", H - 38, TOTAL)
    + series(BEARING, LEFT, GREEN, "bearing", H - 20, TOTAL)
    + series(ANSWERED_FT, LEFT, ORANGE, "answered (fine-tuned 3B)", H - 2, TOTAL)
    + axes(LEFT2, "Gap_ret = presence - bearing (facts)", TOTAL)
    + bars
    + f'<text x="{LEFT2}" y="{H - 20}" font-size="11">'
    f"* reranking is Project 7's result; R1 is the inherited "
    f"baseline.</text></svg>\n"
)
docs = Path(__file__).resolve().parent.parent / "docs"
out = docs / "figure-ladder.svg"
out.write_text(svg, encoding="utf-8", newline="\n")
print("wrote", out, len(svg))

qsvg = (
    f'<svg xmlns="http://www.w3.org/2000/svg" width="560" height="{H}" '
    f'font-family="sans-serif" fill="#222">'
    f'<rect width="560" height="{H}" fill="white"/>'
    + axes(LEFT, "QASPER bearing recall@10 (1,353 questions)", 0.25, "{:.2f}")
    + series(Q_BEARING, LEFT, GREEN, "bearing recall@10", H - 20, 0.25, "{:.3f}")
    + f'<text x="{LEFT}" y="{H - 2}" font-size="11">'
    f"HY1b +0.041 and HY3b +0.044 confirmed; Gap_ret = 0 by "
    f"definition (see README).</text></svg>\n"
)
qout = docs / "figure-qasper.svg"
qout.write_text(qsvg, encoding="utf-8", newline="\n")
print("wrote", qout, len(qsvg))
