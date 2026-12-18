"""Generate docs/figure-ladder.svg from sealed E2-E5 results.
Deterministic, no dependencies. Numbers: reports/E2-hold-summary,
E3-r2-summary, E4-r3-summary, E5-summary (85 facts)."""

from pathlib import Path

RUNGS = ["R0 dense", "R1 +rerank*", "R2 +hybrid", "R3 +aligned chunks"]
PRESENCE = [71, 76, 82, 82]
BEARING = [53, 62, 71, 77]
ANSWERED_FT = [58, 58, 63, 63]
TOTAL = 85
W, H = 920, 380
LEFT, TOP, PW, PH = 70, 50, 380, 260
LEFT2 = 540


def pts(values, left):
    return " ".join(
        f"{left + i * PW / 3:.1f},{TOP + PH - v / TOTAL * PH:.1f}" for i, v in enumerate(values)
    )


def series(values, left, color, label, ly):
    dots = "".join(
        f'<circle cx="{left + i * PW / 3:.1f}" '
        f'cy="{TOP + PH - v / TOTAL * PH:.1f}" r="4" fill="{color}"/>'
        f'<text x="{left + i * PW / 3:.1f}" '
        f'y="{TOP + PH - v / TOTAL * PH - 10:.1f}" font-size="12" '
        f'text-anchor="middle" fill="{color}">{v}</text>'
        for i, v in enumerate(values)
    )
    return (
        f'<polyline points="{pts(values, left)}" fill="none" '
        f'stroke="{color}" stroke-width="2.5"/>{dots}'
        f'<text x="{left}" y="{ly}" font-size="13" '
        f'fill="{color}">{label}</text>'
    )


def axes(left, title):
    out = [f'<text x="{left}" y="30" font-size="15" font-weight="bold">{title}</text>']
    for frac in (0, 0.5, 1.0):
        y = TOP + PH - frac * PH
        out.append(
            f'<line x1="{left}" y1="{y}" x2="{left + PW}" y2="{y}" '
            f'stroke="#ccc"/>'
            f'<text x="{left - 8}" y="{y + 4}" font-size="11" '
            f'text-anchor="end">{int(frac * TOTAL)}</text>'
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
        f'height="{h:.1f}" fill="#c0392b"/>'
        f'<text x="{x + 26:.1f}" y="{TOP + PH - h - 8:.1f}" '
        f'font-size="12" text-anchor="middle" fill="#c0392b">'
        f"{g} ({g / TOTAL:.3f})</text>"
    )

svg = (
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
    f'font-family="sans-serif" fill="#222">'
    f'<rect width="{W}" height="{H}" fill="white"/>'
    + axes(LEFT, "Facts present, bearing, answered (of 85)")
    + series(PRESENCE, LEFT, "#2471a3", "presence", H - 38)
    + series(BEARING, LEFT, "#229954", "bearing", H - 20)
    + series(ANSWERED_FT, LEFT, "#b7950b", "answered (fine-tuned 3B)", H - 2)
    + axes(LEFT2, "Gap_ret = presence - bearing (facts)")
    + bars
    + f'<text x="{LEFT2}" y="{H - 20}" font-size="11">'
    f"* reranking is Project 7's result; R1 is the inherited "
    f"baseline.</text></svg>\n"
)
out = Path(__file__).resolve().parent.parent / "docs" / "figure-ladder.svg"
out.write_text(svg, encoding="utf-8", newline="\n")
print("wrote", out, len(svg))
