"""Quiz reel: 8 words, "How do you say ...?", 3 second countdown, answer, checklist fills in (~50 s).

Usage: python quiz_reel.py bank-quiz/NAME.txt -o OUTDIR_or_FILE.mp4   (--check only validates, --dummy-audio for tests)
Script:  title: ... / episode: 1 / scene: park / topic: Feelings, then 8 lines  English | answer | pronunciation
"""
import argparse, json, math, os, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
JP = os.path.exists(os.path.join(HERE, "tinyvideo.py"))
if JP:
    import tinyvideo as e
    from tinyvideo import sprite
    CAST, LANG, SITE, HANDLE = ["Mika", "Alex"], "Japanese", "Tiny Japanese", "@tinyjapanes"
    FLAG, OTHER = "\U0001F1EF\U0001F1F5", "Also learning French? @tiny.french \U0001F1EB\U0001F1F7"
else:
    import small as e
    from sprites import sprite
    CAST, LANG, SITE, HANDLE = ["Marinette", "Adrien"], "French", "Tiny French", "@tiny.french"
    FLAG, OTHER = "\U0001F1EB\U0001F1F7", "Also learning Japanese? @tinyjapanes \U0001F338"

W, H, FPS, SR, BRAND = e.W, e.H, e.FPS, e.SR, e.BRAND
INK, SOFT, GREEN, WHITE = (46, 44, 52), (130, 122, 132), (79, 154, 110), (255, 255, 255)


def parse(path):
    meta, items = dict(title="", episode="1", scene="park", topic="Words"), []
    for ln in open(path, encoding="utf-8").read().splitlines():
        if "|" in ln:
            p = [x.strip() for x in ln.split("|")]
            if len(p) != 3 or not all(p):
                sys.exit(f"::error::Bad quiz line (need English | answer | pronunciation): {ln}")
            items.append(p)
        elif ":" in ln:
            k, v = ln.split(":", 1); meta[k.strip().lower()] = v.strip()
    if len(items) != 8 or not meta["title"]:
        sys.exit(f"::error::A quiz needs a title and exactly 8 words (found {len(items)}).")
    return meta, items


def say(text, who, path, rate, dummy, english=False):
    if JP:
        kw = dict(voice="en-US-AriaNeural", lang="en") if english else {}
        e.synth(text, "Narrator" if english else who, path, rate, dummy, **kw)
    else:
        voice = "en-US-AriaNeural" if english else e.CHARS[who]["voice"]
        e.synth(text, voice, path, rate, dummy, lang="en" if english else "fr")
    x = e.read_wav(path)
    loud = np.flatnonzero(np.abs(x) > 0.012)   # trim the voice service's silent padding
    return x[max(0, loud[0] - 960): loud[-1] + 1920] if len(loud) else x


def fit(text, size, maxw, bold=True):
    f = e.font(size, bold)
    while f.size > 20 and f.getlength(text) > maxw:
        f = e.font(f.size - 2, bold)
    return f


def scene(meta):
    m = dict(meta)
    bg = (e.make_scene(meta["scene"], m, header=False) if JP else e.make_scene(meta["scene"], m))[0].convert("RGBA")
    return Image.alpha_composite(bg, Image.new("RGBA", (W, H), BRAND + (70,)))


def draw(bg, meta, items, k, shown, left, talking, mouth, tt):
    """One frame. k = current word, shown = number of answers revealed, left = countdown fraction or None."""
    fr = bg.copy(); d = ImageDraw.Draw(fr)
    head = f"LEARN {LANG.upper()}  \u00b7  {meta['topic'].upper()}"
    d.rounded_rectangle((60, 150, W - 60, 232), 41, fill=BRAND)
    d.text((W / 2, 191), head, font=fit(head, 40, W - 180), fill=WHITE, anchor="mm")
    for i in range(8):
        x = 60 + i * 121
        d.rounded_rectangle((x, 252, x + 108, 268), 8, fill=GREEN if i < shown else (255, 255, 255))
    d.rounded_rectangle((60, 296, W - 60, 690), 56, fill=(252, 249, 244))
    d.text((W - 110, 340), f"{k + 1}/8", font=e.font(34), fill=SOFT, anchor="rm")
    en, ans, pron = items[k]
    if shown > k:
        d.text((W / 2, 382), f"{en} =", font=fit(f"{en} =", 44, 860, False), fill=SOFT, anchor="mm")
        d.text((W / 2, 488), ans, font=fit(ans, 120, 880), fill=GREEN, anchor="mm")
        d.text((W / 2, 602), pron, font=fit(pron, 46, 860, False), fill=BRAND, anchor="mm")
    else:
        d.text((W / 2, 392), "How do you say", font=e.font(46, False), fill=SOFT, anchor="mm")
        d.text((W / 2, 496), en, font=fit(en, 112, 880), fill=INK, anchor="mm")
        d.text((W / 2, 598), f"in {LANG}?", font=e.font(42, False), fill=SOFT, anchor="mm")
        if left is not None:
            d.rounded_rectangle((110, 648, 110 + int(860 * max(left, 0.02)), 666), 9, fill=BRAND)
            d.ellipse((96, 320, 176, 400), fill=BRAND)
            d.text((136, 360), str(max(1, math.ceil(left * 3))), font=e.font(48), fill=WHITE, anchor="mm")
    d.rounded_rectangle((60, 720, W - 60, 1256), 44, fill=(252, 249, 244))
    for i, (en_i, ans_i, _) in enumerate(items):
        x, y = (92, 752) if i < 4 else (556, 752)
        y += (i % 4) * 122
        done = i < shown
        if i == k:
            d.rounded_rectangle((x - 12, y - 4, x + 448, y + 110), 24, fill=(255, 236, 178))
        d.ellipse((x, y + 26, x + 52, y + 78), fill=GREEN if done else BRAND)
        d.text((x + 26, y + 52), str(i + 1), font=e.font(28), fill=WHITE, anchor="mm")
        d.text((x + 68, y + (30 if done else 52)), en_i, font=fit(en_i, 38, 366), fill=SOFT if done else INK, anchor="lm")
        if done:
            d.text((x + 68, y + 78), ans_i, font=fit(ans_i, 42, 366), fill=GREEN, anchor="lm")
    for idx, nm in enumerate(CAST):
        sp = talking == nm
        bob = 8 * abs(math.sin(tt * 7)) if sp and mouth else 3 * math.sin(tt * 2 + idx * 1.7)
        s = sprite(nm, int(mouth) if sp else 0, int(tt * FPS + idx * 41) % 97 < 4)
        fr.paste(s, (16 if idx == 0 else W - 16 - s.width, int(1300 - bob)), s)
    return fr


def outro_frame(bg, meta, mouth, tt):
    fr = bg.copy(); d = ImageDraw.Draw(fr)
    d.rounded_rectangle((60, 330, W - 60, 1010), 64, fill=(252, 249, 244))
    for y, text, size, col in ((450, "How many did you", 70, INK), (540, "get out of 8?", 70, INK), (690, "Send this to a friend", 50, SOFT),
                               (760, f"who is learning {LANG}", 50, SOFT), (900, f"Follow {HANDLE}", 56, BRAND)):
        d.text((W / 2, y), text, font=fit(text, size, 880), fill=col, anchor="mm")
    for idx, nm in enumerate(CAST):
        s = sprite(nm, int(mouth) if idx == 0 else 0, int(tt * FPS + idx * 41) % 97 < 4)
        fr.paste(s, (16 if idx == 0 else W - 16 - s.width, int(1180 - 4 * math.sin(tt * 3 + idx))), s)
    return fr


def build(meta, items, tmp, rate, dummy):
    chunks, segs, t = [], [], 0.0

    def add(x, **state):
        nonlocal t
        chunks.append(x); segs.append(dict(start=t, end=t + len(x) / SR, **state)); t += len(x) / SR

    def quiet(sec, **state):
        add(np.zeros(int(sec * SR), np.float32), **state)

    def tick():
        x = np.zeros(SR, np.float32); n = int(0.05 * SR)
        x[:n] = 0.18 * np.sin(2 * np.pi * 1200 * np.arange(n) / SR) * np.linspace(1, 0, n)
        return x

    wav = lambda n: os.path.join(tmp, n + ".wav")
    add(say(f"How many do you know in {LANG}?", None, wav("hook"), "+8%", dummy, True), k=0, shown=0)
    for k, (en, ans, _) in enumerate(items):
        who = CAST[k % 2]
        add(say(f"{en}?", None, wav(f"q{k}"), "+5%", dummy, True), k=k, shown=k)
        for s in range(3):
            add(tick(), k=k, shown=k, count=(1 - s / 3, 1 / 3))
        add(say(ans, who, wav(f"a{k}"), "-15%", dummy), k=k, shown=k + 1, who=who)
        quiet(0.25, k=k, shown=k + 1)
    add(say("How many did you get? Follow for more!", None, wav("end"), "+5%", dummy, True), k=7, shown=8, outro=True)
    quiet(0.6, k=7, shown=8, outro=True)
    audio = np.concatenate(chunks)
    return audio / max(0.01, np.abs(audio).max()) * 0.9, segs, t


def caption(meta, items):
    words = "\n".join(f"\u2022 {en} \u2192 {ans} ({pron})" for en, ans, pron in items)
    tag = LANG.lower()
    return (f"{meta['title']} {FLAG}\n\nHow many did you get out of 8?\n\n{words}\n\nSave this to practise later.\n"
            f"Follow {HANDLE} for more {FLAG}\n{OTHER}\n\n#learn{tag} #{tag}forbeginners #{tag}vocabulary #{tag}quiz #languagelearning #tiny{tag}\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("script"); ap.add_argument("-o", "--out", default="output/quiz")
    ap.add_argument("--dummy-audio", action="store_true"); ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    meta, items = parse(a.script)
    if a.check:
        return print("OK")
    stem = os.path.splitext(os.path.basename(a.script))[0]
    mp4 = a.out if a.out.endswith(".mp4") else os.path.join(a.out, stem + ".mp4")
    base = mp4[:-4]; os.makedirs(os.path.dirname(mp4) or ".", exist_ok=True)
    bg = scene(meta)
    with tempfile.TemporaryDirectory() as tmp:
        audio, segs, total = build(meta, items, tmp, "-10%", a.dummy_audio)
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
            if s.get("outro"):
                fr = outro_frame(bg, meta, mouth[i], tt)
            else:
                left = None
                if "count" in s:
                    top, span = s["count"]; left = top - span * (tt - s["start"])
                fr = draw(bg, meta, items, s["k"], s["shown"], left, s.get("who"), mouth[i], tt)
            p.stdin.write(fr.convert("RGB").tobytes())
        p.stdin.close()
        if p.wait() != 0:
            sys.exit("::error::FFmpeg failed while encoding the quiz.")
    draw(bg, meta, items, 0, 0, None, None, 0, 1.0).convert("RGB").save(base + ".jpg", quality=92)
    open(base + ".caption.txt", "w", encoding="utf-8").write(caption(meta, items))
    json.dump(dict(title=meta["title"], episode=meta["episode"], seconds=round(n / FPS, 1)), open(base + ".json", "w", encoding="utf-8"), ensure_ascii=False)
    print(f"Wrote {mp4} ({n / FPS:.1f}s)")


if __name__ == "__main__":
    main()
