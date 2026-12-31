"""Designed covers for the quiz and shortcut reels (1080x1920, key content inside Instagram's grid crop)."""
from PIL import Image, ImageDraw
import quiz_reel as Q

e, W, H = Q.e, Q.W, Q.H
CREAM, RED, YELLOW = (252, 249, 244), (214, 83, 79), (255, 214, 92)


def _base(bg, label):
    img = Image.alpha_composite(bg, Image.new("RGBA", (W, H), Q.BRAND + (90,)))
    d = ImageDraw.Draw(img)
    f = Q.fit(label, 42, 820)
    w = f.getlength(label) + 80
    d.rounded_rectangle(((W - w) / 2, 270, (W + w) / 2, 356), 43, fill=YELLOW)
    d.text((W / 2, 313), label, font=f, fill=Q.INK, anchor="mm")
    return img, d


def _cast(img):
    for idx, nm in enumerate(Q.CAST):
        s = Q.sprite(nm, 1 if idx == 0 else 0, False)
        s = s.resize((int(s.width * 1.12), int(s.height * 1.12)), Image.LANCZOS)
        img.alpha_composite(s.convert("RGBA"), (-20 if idx == 0 else W - s.width + 20, 1100))


def _line(d, y, text, size, color, bold=True):
    f = Q.fit(text, size, 840, bold)
    d.text((W / 2, y), text, font=f, fill=color, anchor="mm")
    return f.getlength(text)


def quiz(bg, meta, items):
    img, d = _base(bg, f"{Q.LANG.upper()} QUIZ  #{meta['episode']}")
    d.rounded_rectangle((70, 400, W - 70, 1060), 64, fill=CREAM)
    _line(d, 500, "Can you say these", 60, Q.SOFT)
    _line(d, 640, meta["topic"].upper(), 150, Q.BRAND)
    _line(d, 770, f"in {Q.LANG}?", 80, Q.INK)
    for i, (en, _, _) in enumerate(items[:4]):
        x, y = 120 + (i % 2) * 430, 850 + (i // 2) * 96
        d.rounded_rectangle((x, y, x + 410, y + 80), 40, fill=(255, 236, 178))
        d.text((x + 205, y + 40), f"{en} ?", font=Q.fit(f"{en} ?", 40, 370), fill=Q.INK, anchor="mm")
    _cast(img)
    return img.convert("RGB")


def shortcut(bg, m):
    join = ("" if Q.JP else " ").join
    img, d = _base(bg, f"REAL {Q.LANG.upper()}  #{m['episode']}")
    d.rounded_rectangle((70, 400, W - 70, 1070), 64, fill=CREAM)
    _line(d, 490, "Don’t say", 58, Q.SOFT)
    w = _line(d, 590, join(m["long"]), 90, Q.INK)
    d.line(((W - w) / 2 - 10, 596, (W + w) / 2 + 10, 596), fill=RED, width=12)
    _line(d, 705, "people say", 52, Q.SOFT)
    _line(d, 850, join(m["short"]), 180, Q.GREEN)
    _line(d, 990, f"= {m['meaning']}", 60, Q.BRAND)
    _cast(img)
    return img.convert("RGB")
