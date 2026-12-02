"""Optional animation extras for Story mode: slow camera push-in (with a quick punch on ! and ? lines), idle breathing,
emote bubbles (! ? sweat drop sparkles) and a few drifting light motes.

OFF by default: nothing changes unless the environment variable TINY_FX=1 is set, so the live Reels render exactly as before.
"""
import math, os
from PIL import Image, ImageDraw
from .fonts import font

ENV = os.environ.get("TINY_FX") == "1"
ON = ENV


def set_for(stem):
    """Turn the animation on for ONE video: when TINY_FX=1 is set, or when the script's file name ends with -fx
    (for example 202612101200-lost-ticket-fx.txt). Every other video renders exactly as before."""
    global ON
    ON = ENV or str(stem).endswith("-fx")
    return ON


def _back(u):
    """easeOutBack: pops a little past 1.0, then settles."""
    u = max(0.0, min(1.0, u)); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (u - 1) ** 3 + c1 * (u - 1) ** 2


def breath(t, name):
    """Height factor for the idle breathing (about 1%), a little out of step between the two characters."""
    return 1.0 + 0.011 * math.sin(2 * math.pi * t / 3.4 + (0.0 if name == "Mika" else 1.9))


def motes(img, t):
    """A few soft light specks drifting down behind the characters (very subtle)."""
    W, H = img.size; d = ImageDraw.Draw(img, "RGBA")
    for i in range(14):
        x = (i * 173 + 18 * t * (0.6 + 0.15 * (i % 4)) + 26 * math.sin(t * 0.7 + i)) % W
        y = 260 + (i * 211 + 34 * t * (0.7 + 0.12 * (i % 3))) % (H - 700)
        r = 4 + (i % 3) * 2
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 246, 232, 96))


def camera(img, seg, poses, t):
    """Slow push-in over each line, leaning toward the speaker; a quick extra punch on ! or ? lines."""
    W, H = img.size
    u = max(0.0, min(1.0, (t - seg["t0"]) / max(0.01, seg["t1"] - seg["t0"])))
    z = 1.0 + 0.06 * u
    if (seg.get("jp") or "").rstrip().endswith(("！", "!", "？", "?")):
        z += 0.035 * math.sin(math.pi * max(0.0, min(1.0, (u - 0.1) / 0.45)))
    sp = seg.get("speaker"); P = poses.get(sp)
    cx = P["x"] if (P and P.get("vis")) else W / 2
    cx = W / 2 + (cx - W / 2) * 0.55                     # lean toward the speaker, keep both in frame
    bw, bh = W / z, H / z
    x0 = min(max(cx - bw / 2, 0), W - bw); y0 = min(max(H * 0.42 - bh / 2, 0), H - bh)
    return img.crop((int(x0), int(y0), int(x0 + bw), int(y0 + bh))).resize((W, H), Image.BILINEAR)


def _star(d, cx, cy, r, fill):
    pts = []
    for k in range(8):
        a = math.pi / 4 * k - math.pi / 2; rr = r if k % 2 == 0 else r * 0.34
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=fill)


def _bubble(d, cx, cy, r, ch, col):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 255, 255, 240), outline=(52, 40, 44, 255), width=max(2, int(r * 0.07)))
    d.polygon([(cx - r * 0.45, cy + r * 0.8), (cx - r * 0.1, cy + r * 1.35), (cx + r * 0.1, cy + r * 0.88)], fill=(255, 255, 255, 240))
    d.text((cx, cy - r * 0.04), ch, font=font(int(r * 1.35)), fill=col, anchor="mm")


def emote(d, kind, cx, cy, s, t):
    """kind: ! ? sweat sparkle ; s = pop-in scale (0..1.15)."""
    r = 52 * s
    if r < 4: return
    if kind in ("!", "?"):
        _bubble(d, cx, cy, r, kind, (226, 70, 70, 255) if kind == "!" else (74, 112, 200, 255))
    elif kind == "sweat":
        w = r * 0.62
        d.polygon([(cx, cy - r * 0.95), (cx - w, cy + r * 0.1), (cx + w, cy + r * 0.1)], fill=(132, 190, 245, 235))
        d.ellipse((cx - w, cy - r * 0.35, cx + w, cy + r * 0.85), fill=(132, 190, 245, 235))
        d.ellipse((cx - w * 0.45, cy - r * 0.05, cx - w * 0.05, cy + r * 0.35), fill=(255, 255, 255, 170))
    elif kind == "sparkle":
        for k, (dx, dy, rr) in enumerate(((0, 0, 1.0), (-1.05, 0.7, 0.6), (0.95, 0.85, 0.5))):
            tw = 0.75 + 0.25 * math.sin(t * 7 + k * 2.1)
            _star(d, cx + dx * r, cy + dy * r, r * rr * tw, (255, 214, 92, 245))


EMOTE_OF = {"surprised": "!", "confused": "?", "worried": "sweat", "embarrassed": "sweat", "sad": "sweat",
            "happy": "sparkle", "excited": "sparkle", "laugh": "sparkle"}


def emotes(img, seg, poses, heads, t):
    """Pop an emote bubble beside each visible character's head that matches their current expression."""
    d = ImageDraw.Draw(img, "RGBA"); tt = t - seg["t0"]
    for n, (x, ytop) in heads.items():
        kind = EMOTE_OF.get(poses[n].get("expr"))
        if not kind: continue
        s = _back(tt / 0.28)
        emote(d, kind, int(x + 120), int(ytop + 30 + 5 * math.sin(tt * 6)), s, t)
