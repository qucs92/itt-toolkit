from pathlib import Path
from PIL import Image, ImageDraw

K = 4
DARK, WHITE, RED = (35, 25, 25, 255), (255, 255, 255, 255), (95, 25, 30, 255)
out = Path("faces")
out.mkdir(exist_ok=True)

def box(x, y, w, h):
    return [(x - w / 2) * K, (y - h / 2) * K, (x + w / 2) * K, (y + h / 2) * K]

for mood, eye_h, pupil, brow in [("happy", 92, 46, -5), ("neutral", 76, 38, -3),
        ("scared", 108, 22, 20), ("sad", 74, 44, 20), ("angry", 64, 34, -26), ("creepy", 112, 16, -12)]:
    img = Image.new("RGBA", (512 * K, 512 * K), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    def line(points, width):
        pts = [(x * K, y * K) for x, y in points]
        d.line(pts, fill=DARK, width=width * K, joint="curve")
        for x, y in (pts[0], pts[-1]):
            r = width * K / 2
            d.ellipse([x - r, y - r, x + r, y + r], fill=DARK)

    for s in (-1, 1):
        x = 256 + s * 68
        d.ellipse(box(x, 220, 84, eye_h), fill=WHITE, outline=DARK, width=8 * K)
        py = 232 if mood == "sad" else 222
        d.ellipse(box(x - s * 6, py, pupil, pupil), fill=DARK)
        d.ellipse(box(x - s * 6 + 8, py - 8, pupil / 3, pupil / 3), fill=WHITE)
        y = 220 - eye_h / 2 - 24 + (16 if mood == "angry" else 0)
        inner, outer = (x - s * 40, y - brow), (x + s * 40, y + brow * 0.3)
        line([inner, outer], 15)

    if mood in ("happy", "creepy"):
        w, h = (230, 130) if mood == "creepy" else (150, 124)
        d.chord(box(256, 305, w, h), 0, 180, fill=RED, outline=DARK, width=7 * K)
        d.rectangle([(256 - w * 0.38) * K, 308 * K, (256 + w * 0.38) * K, 326 * K], fill=WHITE)
    elif mood == "scared":
        d.ellipse(box(256, 345, 60, 78), fill=RED, outline=DARK, width=7 * K)
    elif mood == "neutral":
        line([(218, 340), (294, 336)], 13)
    else:
        line([(256 + i * 9, 325 + 0.9 * i * i) for i in range(-6, 7)], 13)

    img.crop((51 * K, 51 * K, 461 * K, 461 * K)).resize((512, 512), Image.LANCZOS).save(out / (mood + ".png"))
    print("Da tao", mood)
