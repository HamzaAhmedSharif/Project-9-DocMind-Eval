"""Generate docs/social-preview.png (1280x640) from sealed numbers.
Hamza uploads it by hand in GitHub repo settings; not uploaded here."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1280, 640
img = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(img)


def font(size, bold=False):
    names = [
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
        if bold
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for n in names:
        try:
            return ImageFont.truetype(n, size)
        except OSError:
            continue
    return ImageFont.load_default()


d.rectangle([0, 0, W, 14], fill="#0072B2")
d.text((70, 70), "Present but Not Answerable", font=font(64, True), fill="#222222")
d.text(
    (70, 155),
    "Retrieval quality vs answerability, measured",
    font=font(36),
    fill="#444444",
)
lines = [
    ("Bearing 53/85 -> 77/85 across the retrieval ladder (HOLD)", "#009E73"),
    ("Hybrid +0.041, aligned chunking +0.044 confirmed on QASPER", "#0072B2"),
    ("150-word windows cut 16.3% of evidence sentences; aligned: 7.2%", "#D55E00"),
    ("Pre-registered. Sealed traces. Inconclusive reported as inconclusive.", "#444444"),
]
y = 260
for text, color in lines:
    d.ellipse([70, y + 14, 92, y + 36], fill=color)
    d.text((115, y), text, font=font(33), fill="#222222")
    y += 78
d.text(
    (70, H - 70),
    "Project 9 - the evaluation chapter of the DocMind series",
    font=font(28),
    fill="#666666",
)
out = Path(__file__).resolve().parent.parent / "docs" / "social-preview.png"
img.save(out)
print("wrote", out, out.stat().st_size)
