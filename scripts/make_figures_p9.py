"""Generate the P9 release figures (funnel, scale, taxonomy).

Deterministic, stdlib only, Okabe-Ito colourblind-safe palette.
Every number is a sealed result hardcoded here with its source;
docs/figures.md carries the captions and definitions. Regenerating
must reproduce the committed SVGs byte for byte.

Sources:
- HOLD funnel: reports/E5-answerability.md (85 facts; FT answered).
- QASPER funnel: reports/A6-corrections.md / A6-summary.json
  (reachable subset, 885 questions; presence/bearing rates).
  The original HY4c gaps 0.0785 (R1) / 0.0639 (R3) are superseded
  by the reachable-only 0.0791 / 0.0633 plotted here.
- Scale: reports/A5-summary.json (sealed partition, seed 20261211,
  with 95% CIs) and reports/A6-6-summary.json (seeds 20261212-15;
  means and min-max computed from that file, see docs/figures.md).
- Taxonomy: reports/A6-corrections.md (fragment/spurious splits)
  and reports/A4-4-summary.json (HY5c answered rates, base primary;
  qwen3:8b exploratory only).
"""

import math
from pathlib import Path
from xml.sax.saxutils import escape

BLUE, GREEN, ORANGE, VERMILION = "#0072B2", "#009E73", "#E69F00", "#D55E00"
GREY, DARK = "#888888", "#222222"
DOCS = Path(__file__).resolve().parent.parent / "docs"


def svg_open(width, height, title, desc):
    return [
        (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" '
            f'height="{height}" viewBox="0 0 {width} {height}" '
            f'font-family="sans-serif" fill="{DARK}" role="img">'
        ),
        f"<title>{escape(title)}</title>",
        f"<desc>{escape(desc)}</desc>",
        f'<rect width="{width}" height="{height}" fill="white"/>',
    ]


def text(x, y, content, size=12, anchor="middle", fill=DARK, bold=False):
    weight = ' font-weight="bold"' if bold else ""
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" '
        f'text-anchor="{anchor}" fill="{fill}"{weight}>'
        f"{escape(content)}</text>"
    )


def write_svg(name, parts):
    out = DOCS / name
    out.write_text("\n".join(parts) + "</svg>\n", encoding="utf-8", newline="\n")
    print("wrote", out)


# ---------------------------------------------------------------- funnel
# (panel title, [(stage, rate, label), ...]); answered is FT on HOLD.
FUNNEL_PANELS = [
    (
        "HOLD R1 (85 facts)",
        [
            ("all facts", 1.0, "85/85"),
            ("presence", 76 / 85, "76/85"),
            ("bearing", 62 / 85, "62/85"),
            ("answered (FT)", 58 / 85, "58/85"),
        ],
    ),
    (
        "HOLD R3 (85 facts)",
        [
            ("all facts", 1.0, "85/85"),
            ("presence", 82 / 85, "82/85"),
            ("bearing", 77 / 85, "77/85"),
            ("answered (FT)", 63 / 85, "63/85"),
        ],
    ),
    (
        "QASPER R1 reachable (885 q)",
        [
            ("all questions", 1.0, "1.000"),
            ("presence", 0.261, "0.261"),
            ("bearing", 0.1819, "0.182"),
        ],
    ),
    (
        "QASPER R3 reachable (885 q)",
        [
            ("all questions", 1.0, "1.000"),
            ("presence", 0.3514, "0.351"),
            ("bearing", 0.2881, "0.288"),
        ],
    ),
]
STAGE_COLOURS = [GREY, BLUE, GREEN, ORANGE]


def funnel_figure():
    width, height = 980, 430
    parts = svg_open(
        width,
        height,
        "Presence to bearing to answered funnel, HOLD and QASPER, R1 and R3",
        "HOLD bearing rises 62/85 at R1 to 77/85 at R3 while FT answered "
        "rises 58/85 to 63/85. QASPER reachable presence 0.261 to 0.351 "
        "and bearing 0.182 to 0.288 from R1 to R3.",
    )
    parts.append(
        text(
            width / 2,
            28,
            "Where the answer is lost: presence, bearing, answered",
            size=16,
            bold=True,
        )
    )
    panel_w, top, bar_h, gap = 225, 70, 52, 14
    for i, (title, stages) in enumerate(FUNNEL_PANELS):
        left = 30 + i * (panel_w + 18)
        parts.append(text(left + panel_w / 2, 54, title, size=13, bold=True))
        for j, (stage, rate, label) in enumerate(stages):
            y = top + j * (bar_h + gap)
            bar_w = max(46.0, rate * panel_w)
            x = left + (panel_w - bar_w) / 2
            parts.append(
                f'<rect x="{x:.1f}" y="{y}" width="{bar_w:.1f}" '
                f'height="{bar_h}" fill="{STAGE_COLOURS[j]}"/>'
            )
            parts.append(text(left + panel_w / 2, y + 22, stage, size=12, fill="white"))
            parts.append(text(left + panel_w / 2, y + 40, label, size=12, fill="white", bold=True))
    notes = [
        "HOLD answered is the fine-tuned 3B (base: 66/85 at R1, 69/85 at R3).",
        "QASPER rates are question-unit means on the HY4c reachable subset;",
        "answered by evidence group is pooled R1+R3 (taxonomy figure).",
        "Gap R1 0.0791 (fragment 32, spurious 38); R3 0.0633 (fragment 13, spurious 43).",
    ]
    for k, note in enumerate(notes):
        parts.append(text(30, height - 58 + k * 16, note, size=11, anchor="start"))
    write_svg("figure-funnel.svg", parts)


# ----------------------------------------------------------------- scale
# N, R0, R0 CI, R3, R3 CI (sealed A5 partition).
SCALE_SEALED = [
    (1, 0.5652, (0.5416, 0.5881), 0.6868, (0.6653, 0.7087)),
    (4, 0.4006, (0.3775, 0.4237), 0.5524, (0.5299, 0.5758)),
    (16, 0.2660, (0.2452, 0.2873), 0.4241, (0.4009, 0.4473)),
    (24, 0.2366, (0.2162, 0.2576), 0.3864, (0.3630, 0.4098)),
    (64, 0.1856, (0.1673, 0.2043), 0.3241, (0.3009, 0.3481)),
    (207, 0.1344, (0.1185, 0.1506), 0.2536, (0.2326, 0.2753)),
    (414, 0.1060, (0.0920, 0.1203), 0.2159, (0.1952, 0.2370)),
]
# N, R0 mean/min/max, R3 mean/min/max over A6.6 seeds 20261212-15.
SCALE_A66 = [
    (4, (0.4005, 0.3949, 0.4071), (0.5532, 0.5500, 0.5552)),
    (24, (0.2411, 0.2351, 0.2457), (0.3891, 0.3826, 0.3919)),
    (64, (0.1857, 0.1848, 0.1864), (0.3203, 0.3149, 0.3246)),
    (207, (0.1344, 0.1316, 0.1369), (0.2510, 0.2464, 0.2535)),
]


def scale_figure():
    width, height = 920, 480
    left, top, plot_w, plot_h = 80, 60, 780, 330
    parts = svg_open(
        width,
        height,
        "Question-unit bearing against searchable corpus size",
        "R3 bearing falls from 0.6868 at N=1 paper to 0.2159 at N=414; "
        "R0 falls from 0.5652 to 0.1060. A6.6 four-seed means track the "
        "sealed curve.",
    )
    parts.append(
        text(
            width / 2,
            30,
            "Bearing falls as the searchable corpus grows (QASPER, descriptive)",
            size=16,
            bold=True,
        )
    )

    def x_of(n):
        return left + math.log2(n) / math.log2(414) * plot_w

    def y_of(v):
        return top + plot_h - v / 0.75 * plot_h

    for frac in (0.0, 0.25, 0.5, 0.75):
        y = y_of(frac)
        parts.append(
            f'<line x1="{left}" y1="{y:.1f}" x2="{left + plot_w}" y2="{y:.1f}" stroke="#cccccc"/>'
        )
        parts.append(text(left - 8, y + 4, f"{frac:.2f}", size=11, anchor="end"))
    for n, *_ in SCALE_SEALED:
        parts.append(text(x_of(n), top + plot_h + 22, str(n), size=11))
    parts.append(
        text(
            left + plot_w / 2,
            top + plot_h + 46,
            "searchable corpus size N (papers, log scale)",
            size=12,
        )
    )
    parts.append(
        f'<text x="22" y="{top + plot_h / 2:.1f}" font-size="12" '
        f'text-anchor="middle" transform="rotate(-90 22 '
        f'{top + plot_h / 2:.1f})">question-unit bearing</text>'
    )
    for rung, colour, value_idx, ci_idx in (
        ("R3", GREEN, 3, 4),
        ("R0", BLUE, 1, 2),
    ):
        points = " ".join(f"{x_of(row[0]):.1f},{y_of(row[value_idx]):.1f}" for row in SCALE_SEALED)
        parts.append(
            f'<polyline points="{points}" fill="none" stroke="{colour}" stroke-width="2.5"/>'
        )
        for row in SCALE_SEALED:
            x, y = x_of(row[0]), y_of(row[value_idx])
            lo, hi = row[ci_idx]
            parts.append(
                f'<line x1="{x:.1f}" y1="{y_of(lo):.1f}" x2="{x:.1f}" '
                f'y2="{y_of(hi):.1f}" stroke="{colour}" stroke-width="1.5"/>'
            )
            parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="{colour}"/>')
            parts.append(text(x, y - 12, f"{row[value_idx]:.4f}", size=10, fill=colour))
        legend_y = top + 18 if rung == "R3" else top + 40
        parts.append(
            f'<line x1="{left + plot_w - 210}" y1="{legend_y - 4}" '
            f'x2="{left + plot_w - 180}" y2="{legend_y - 4}" '
            f'stroke="{colour}" stroke-width="2.5"/>'
        )
        parts.append(
            text(
                left + plot_w - 172,
                legend_y,
                f"{rung} sealed (A5, 95% CI)",
                size=12,
                anchor="start",
            )
        )
    # A6.6 four-seed means as open diamonds with min-max whiskers.
    for n, r0, r3 in SCALE_A66:
        for stats, colour in ((r0, BLUE), (r3, GREEN)):
            mean, lo, hi = stats
            x, y = x_of(n) + 7, y_of(mean)
            parts.append(
                f'<line x1="{x:.1f}" y1="{y_of(lo):.1f}" x2="{x:.1f}" '
                f'y2="{y_of(hi):.1f}" stroke="{colour}" stroke-width="1"/>'
            )
            parts.append(
                f'<path d="M {x:.1f} {y - 6:.1f} L {x + 6:.1f} {y:.1f} '
                f'L {x:.1f} {y + 6:.1f} L {x - 6:.1f} {y:.1f} Z" '
                f'fill="white" stroke="{colour}" stroke-width="2"/>'
            )
    notes = [
        "Open diamonds: A6.6 mean over seeds 20261212-15 (whisker = min-max), offset right.",
        "Descriptive curve, no verdict and no selection (Addendum A5). HOLD is a separate",
        "24-paper point with a different question style and is not plotted on this curve.",
    ]
    for k, note in enumerate(notes):
        parts.append(text(left, height - 44 + k * 16, note, size=11, anchor="start"))
    write_svg("figure-scale.svg", parts)


# -------------------------------------------------------------- taxonomy
# Present-not-bearing split: (panel, [(rung, fragment, spurious), ...])
TAXONOMY_PNB = [
    ("A. QASPER reachable PNB", [("R1", 32, 38), ("R3", 13, 43)]),
    ("B. HOLD PNB (facts)", [("R1", 6, 8), ("R3", 0, 5)]),
]
# HY5c answered rate by evidence group, pooled R1+R3 pairs.
# (group, base rate, base label, qwen exploratory rate)
TAXONOMY_ANSWERED = [
    ("bearing", 0.637, "265/416", 0.6274),
    ("fragment", 0.5333, "24/45", 0.4889),
    ("spurious", 0.5679, "46/81", 0.5062),
    ("neither", 0.0326, "40/1228", 0.0261),
]


def taxonomy_figure():
    width, height = 980, 470
    parts = svg_open(
        width,
        height,
        "Present-not-bearing taxonomy and answered rate by evidence group",
        "QASPER present-not-bearing at R1 is fragment 32 and spurious 38; "
        "at R3 fragment 13 and spurious 43. Base answered rates: bearing "
        "0.637, fragment 0.533, spurious 0.568, neither 0.033. HY5c "
        "inconclusive.",
    )
    parts.append(
        text(width / 2, 28, "Present but not bearing: fragment vs spurious", size=16, bold=True)
    )
    # Panels A and B: stacked PNB counts.
    for i, (title, rows) in enumerate(TAXONOMY_PNB):
        left = 40 + i * 300
        parts.append(text(left + 120, 58, title, size=13, bold=True))
        max_total = max(f + s for _, f, s in rows)
        for j, (rung, fragment, spurious) in enumerate(rows):
            y = 86 + j * 74
            parts.append(text(left, y + 26, rung, size=12, anchor="start", bold=True))
            x = left + 44
            for value, colour, name in (
                (fragment, ORANGE, "fragment"),
                (spurious, VERMILION, "spurious"),
            ):
                bar_w = value / max_total * 196
                if value:
                    parts.append(
                        f'<rect x="{x:.1f}" y="{y}" width="{bar_w:.1f}" '
                        f'height="40" fill="{colour}"/>'
                    )
                    parts.append(
                        text(x + bar_w / 2, y + 25, str(value), size=12, fill="white", bold=True)
                    )
                x += bar_w
            parts.append(
                text(
                    left + 44,
                    y + 58,
                    f"fragment {fragment} / spurious {spurious} (total {fragment + spurious})",
                    size=11,
                    anchor="start",
                )
            )
    parts.append(
        text(
            40,
            262,
            "Fragment = answer span in a chunk overlapping the evidence sentence.",
            size=11,
            anchor="start",
        )
    )
    parts.append(
        text(
            40,
            280,
            "Spurious = span present elsewhere; the evidence sentence is not whole.",
            size=11,
            anchor="start",
        )
    )
    # Panel C: answered rate by group (separate panel, own scale).
    left, top, plot_w, plot_h = 660, 86, 280, 210
    parts.append(
        text(left + plot_w / 2, 58, "C. Answered rate by group (HY5c)", size=13, bold=True)
    )
    for frac in (0.0, 0.5, 1.0):
        y = top + plot_h - frac * plot_h
        parts.append(
            f'<line x1="{left}" y1="{y:.1f}" x2="{left + plot_w}" y2="{y:.1f}" stroke="#cccccc"/>'
        )
        parts.append(text(left - 6, y + 4, f"{frac:.1f}", size=10, anchor="end"))
    colours = [GREEN, ORANGE, VERMILION, GREY]
    for j, (group, rate, label, qwen) in enumerate(TAXONOMY_ANSWERED):
        x = left + 18 + j * 68
        bar_h = rate * plot_h
        parts.append(
            f'<rect x="{x}" y="{top + plot_h - bar_h:.1f}" width="42" '
            f'height="{bar_h:.1f}" fill="{colours[j]}"/>'
        )
        parts.append(text(x + 21, top + plot_h - bar_h - 22, f"{rate:.3f}", size=11, bold=True))
        parts.append(text(x + 21, top + plot_h - bar_h - 8, label, size=9))
        qy = top + plot_h - qwen * plot_h
        parts.append(
            f'<line x1="{x - 4}" y1="{qy:.1f}" x2="{x + 46}" '
            f'y2="{qy:.1f}" stroke="{DARK}" stroke-width="2"/>'
        )
        parts.append(text(x + 21, top + plot_h + 18, group, size=11))
    notes = [
        "Bars: base llama3.2:3b, primary arm, pooled R1+R3 pairs. Black tick: qwen3:8b,",
        "exploratory only, never a verdict. Bearing minus present-not-bearing = 0.0815",
        "[-0.0206, 0.1842] against a 0.15 floor: HY5c INCONCLUSIVE. Title by the",
        "pre-registered A8.3 rule: Where RAG Loses the Answer.",
    ]
    for k, note in enumerate(notes):
        parts.append(text(40, height - 70 + k * 16, note, size=11, anchor="start"))
    write_svg("figure-taxonomy.svg", parts)


if __name__ == "__main__":
    funnel_figure()
    scale_figure()
    taxonomy_figure()
