"""Shortcut reel: the textbook phrase sits on a stretchy banner held by the two characters, loses a word and squeezes into what people really say.

Usage: python shortcut_reel.py bank-short/NAME.txt -o OUTDIR_or_FILE.mp4   (--check only validates)
Script keys: title, episode, scene, long (tiles split by |), drop (optional tile), short (tiles), meaning, pron, long2, short2, meaning2
"""
import argparse, json, math, os, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw
import quiz_reel as Q

e, W, H, FPS, SR = Q.e, Q.W, Q.H, Q.FPS, Q.SR
CREAM, RED = (252, 249, 244), (214, 83, 79)
NEED = ("title", "long", "short", "meaning", "pron", "long2", "short2", "meaning2")


def parse(path):
    m = dict(episode="1", scene="cafe", drop="")
    for ln in open(path, encoding="utf-8").read().splitlines():
        if ":" in ln:
            k, v = ln.split(":", 1); m[k.strip().lower()] = v.strip()
    miss = [k for k in NEED if not m.get(k)]
    if miss:
        sys.exit("::error::Shortcut script is missing: " + ", ".join(miss))
    for k in ("long", "short"):
        m[k] = [t.strip() for t in m[k].split("|")]
    if m["drop"] and m["drop"] not in m["long"]:
        sys.exit("::error::'drop' must be one of the tiles in 'long'.")
    return m


def joined(tiles):
    return ("" if Q.JP else " ").join(tiles)


def build(m, tmp, dummy):
    chunks, segs, t = [], [], 0.0

    def add(x, **state):
        nonlocal t
        chunks.append(x); segs.append(dict(start=t, end=t + len(x) / SR, **state)); t += len(x) / SR

    def quiet(sec, **state):
        add(np.zeros(int(sec * SR), np.float32), **state)

    n = [0]

    def speak(text, english=True, who=None, rate="+4%", **state):
        n[0] += 1
        x = Q.say(text, who or Q.CAST[0], os.path.join(tmp, f"s{n[0]}.wav"), rate, dummy, english)
        add(x, cap=text, who=None if english else (who or Q.CAST[0]), **state)

    long_t, short_t, drop = m["long"], m["short"], m["drop"]
    kept = [x for x in long_t if x != drop]
    a, b = Q.CAST
    base = dict(tiles=short_t, head=f"Real {Q.LANG}")
    speak(f"You studied {Q.LANG}. Then someone says:", **base)
    speak(joined(short_t), False, a, "-10%", **base)
    quiet(0.3, **base)
    speak(f"It just means: {m['meaning']}.", tiles=short_t, head=f"= {m['meaning']}")
    speak("You learned the long way.", tiles=long_t, head="The textbook way")
    speak(joined(long_t), False, b, "-15%", tiles=long_t, head="The textbook way")
    if drop:
        speak(f"Step one. Throw away one piece.", tiles=long_t, head=f"1. Drop {drop}", fall=True)
        quiet(0.5, tiles=kept, head=f"1. Drop {drop}")
    speak("Say it fast, and it squeezes.", tiles=kept, head=f"{2 if drop else 1}. Say it fast", squeeze=short_t)
    speak(joined(short_t), False, a, "-5%", tiles=short_t, head=f"= {m['meaning']}")
    quiet(0.3, tiles=short_t, head=f"= {m['meaning']}")
    two = [m["short2"]]
    speak("Same trick here.", tiles=[m["long2"]], head="One more")
    speak(m["long2"], False, b, "-12%", tiles=[m["long2"]], head="One more")
    speak(m["short2"], False, a, "-8%", tiles=two, head=f"= {m['meaning2']}")
    quiet(0.4, tiles=two, head=f"= {m['meaning2']}")
    speak("Your turn. Say the short one out loud!", tiles=short_t, head="Your turn!")
    quiet(1.6, tiles=short_t, head="Your turn!", cap="...")
    speak(f"Follow for more real {Q.LANG}.", tiles=short_t, head=f"Follow {Q.HANDLE}")
    quiet(0.5, tiles=short_t, head=f"Follow {Q.HANDLE}", cap=f"Follow for more real {Q.LANG}.")
    audio = np.concatenate(chunks)
    return audio / max(0.01, np.abs(audio).max()) * 0.9, segs, t


def widths(tiles):
    size = 92
    while True:
        f = e.font(size)
        w = [int(f.getlength(x)) + 60 for x in tiles]
        if sum(w) <= 900 or size <= 34:
            return f, w
        size -= 4


def tile(text, f, w, col):
    im = Image.new("RGBA", (max(w, 8), 170), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((3, 0, max(w - 4, 5), 169), 24, fill=col)
    full = Image.new("RGBA", (max(int(f.getlength(text)) + 20, 8), 170), (0, 0, 0, 0))
    ImageDraw.Draw(full).text((full.width / 2, 85), text, font=f, fill=Q.WHITE, anchor="mm")
    if full.width > w - 12:
        full = full.resize((max(w - 12, 4), 170), Image.LANCZOS)
    im.alpha_composite(full, ((im.width - full.width) // 2, 0))
    return im


def draw(bg, m, s, u, mouth, tt):
    """One frame; u = progress 0..1 through the current segment."""
    fr = bg.copy(); d = ImageDraw.Draw(fr)
    d.rounded_rectangle((60, 150, W - 60, 236), 43, fill=Q.BRAND)
    d.text((W / 2, 193), m["title"], font=Q.fit(m["title"], 44, W - 180), fill=Q.WHITE, anchor="mm")
    d.rounded_rectangle((90, 300, W - 90, 560), 52, fill=CREAM)
    d.text((W / 2, 400), s["head"], font=Q.fit(s["head"], 92, 820), fill=Q.INK, anchor="mm")
    sub = m["pron"] if s["tiles"] == m["short"] else ""
    if sub:
        d.text((W / 2, 500), sub, font=Q.fit(sub, 46, 820, False), fill=Q.BRAND, anchor="mm")
    tiles = s["tiles"]
    f, w = widths(tiles)
    if s.get("squeeze"):
        p = min(1.0, u / 0.85); p = p * p * (3 - 2 * p)
        if p < 0.7:
            w = [int(x * (1 - 0.55 * p / 0.7)) for x in w]
        else:
            tiles = s["squeeze"]; f, w = widths(tiles)
            pop = 1 + 0.18 * math.sin(math.pi * min(1, (p - 0.7) / 0.3))
            w = [int(x * pop) for x in w]
    total = sum(w)
    left = (W - total) // 2
    spread = max(0, min(1, (total - 250) / 650))
    for idx, nm in enumerate(Q.CAST):
        sp = s.get("who") == nm
        bob = 8 * abs(math.sin(tt * 7)) if sp and mouth else 3 * math.sin(tt * 2 + idx * 1.7)
        sprite = Q.sprite(nm, int(mouth) if sp else 0, int(tt * FPS + idx * 41) % 97 < 4)
        x = int(110 - 110 * spread) if idx == 0 else int(W - sprite.width - 110 + 110 * spread)
        fr.paste(sprite, (x, int(640 - bob)), sprite)
    y = 1100
    d.rounded_rectangle((left - 34, y - 22, left + total + 34, y + 192), 40, fill=CREAM)
    x = left
    for text, width in zip(tiles, w):
        falling = s.get("fall") and text == m["drop"]
        col = RED if text == m["drop"] else Q.GREEN if tiles == m["short"] else Q.BRAND
        im = tile(text, f, width, col)
        if falling and u > 0.5:
            q = min(1, (u - 0.5) / 0.5)
            im = im.rotate(-50 * q, expand=True)
            fr.paste(im, (x, int(y + 520 * q * q)), im)
        else:
            fr.paste(im, (x, y), im)
        x += width
    for hx in (left - 34, left + total + 34):
        d.ellipse((hx - 34, y + 51, hx + 34, y + 119), fill=(253, 227, 203), outline=(240, 205, 178), width=5)
    cap = s.get("cap", "")
    if cap:
        words = cap.split(" ")
        size = 56
        while size > 28 and e.font(size).getlength(cap) > 860:
            size -= 2
        f = e.font(size); total_w = f.getlength(cap); cx = (W - total_w) / 2
        d.rounded_rectangle((cx - 36, 1450, cx + total_w + 36, 1560), 30, fill=CREAM)
        chars, seen, goal = len(cap), 0, u * len(cap)
        for wd in words:
            ww = f.getlength(wd)
            on = seen <= goal < seen + len(wd) + 1
            if on:
                d.rounded_rectangle((cx - 8, 1466, cx + ww + 8, 1544), 14, fill=Q.BRAND)
            d.text((cx, 1505), wd, font=f, fill=Q.WHITE if on else Q.INK, anchor="lm")
            cx += f.getlength(wd + " "); seen += len(wd) + 1
    return fr


def caption(m):
    tag = Q.LANG.lower()
    return (f"{m['title']} {Q.FLAG}\n\n{joined(m['long'])} \u2192 {joined(m['short'])} ({m['pron']}) = {m['meaning']}\n"
            f"{m['long2']} \u2192 {m['short2']} = {m['meaning2']}\n\nCasual speech: use it with friends.\nSave this so you catch it next time.\n"
            f"Follow {Q.HANDLE} for more {Q.FLAG}\n{Q.OTHER}\n\n#learn{tag} #spoken{tag} #{tag}forbeginners #{tag}listening #languagelearning #tiny{tag}\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("script"); ap.add_argument("-o", "--out", default="output/short")
    ap.add_argument("--dummy-audio", action="store_true"); ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    m = parse(a.script)
    if a.check:
        return print("OK")
    stem = os.path.splitext(os.path.basename(a.script))[0]
    mp4 = a.out if a.out.endswith(".mp4") else os.path.join(a.out, stem + ".mp4")
    base = mp4[:-4]; os.makedirs(os.path.dirname(mp4) or ".", exist_ok=True)
    bg = Q.scene(m)
    with tempfile.TemporaryDirectory() as tmp:
        audio, segs, total = build(m, tmp, a.dummy_audio)
        n = int(total * FPS); mouth = e.mouth_levels(audio, n)
        e.write_wav(os.path.join(tmp, "final.wav"), audio)
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-i", os.path.join(tmp, "final.wav"), "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p",
                              "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "-t", f"{n / FPS:.2f}", mp4], stdin=subprocess.PIPE)
        j = 0
        for i in range(n):
            tt = i / FPS
            while j < len(segs) - 1 and tt >= segs[j]["end"]:
                j += 1
            s = segs[j]
            u = (tt - s["start"]) / max(0.01, s["end"] - s["start"])
            p.stdin.write(draw(bg, m, s, u, mouth[i], tt).convert("RGB").tobytes())
        p.stdin.close()
        if p.wait() != 0:
            sys.exit("::error::FFmpeg failed while encoding the shortcut reel.")
    cover = dict(tiles=m["short"], head=f"= {m['meaning']}")
    draw(bg, m, cover, 0, 0, 1.0).convert("RGB").save(base + ".jpg", quality=92)
    open(base + ".caption.txt", "w", encoding="utf-8").write(caption(m))
    json.dump(dict(title=m["title"], episode=m["episode"], seconds=round(n / FPS, 1)), open(base + ".json", "w", encoding="utf-8"), ensure_ascii=False)
    print(f"Wrote {mp4} ({n / FPS:.1f}s)")


if __name__ == "__main__":
    main()
