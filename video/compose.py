"""Adds captions, the chart, the end card and a soft synth track to the rendered shots."""
import json, math, pathlib, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont
root = pathlib.Path(__file__).resolve().parents[1]; FF, FONT, URL = sys.argv[1:4]
only = [int(v) for v in sys.argv[4:]]
W, H, FPS = 1080, 1920, 30
INK, INK2, BG, BLUE, GRID = "#efefef", "#b4bac4", "#10151d", "#338ced", "#38404c"
def font(s, w=700):
    f = ImageFont.truetype(FONT, s)
    try: ax = f.get_variation_axes(); f.set_variation_by_axes([w if b"eight" in a["name"] else a["default"] for a in ax])
    except OSError: pass
    return f
ease = lambda t: (lambda t: 1 - (1 - t) ** 3)(max(0, min(1, t)))
def text(im, y, s, size, col=INK, a=1, w=700, x=W // 2, anchor="ma"):
    if a <= 0: return
    f = font(size, w); l = Image.new("RGBA", im.size); d = ImageDraw.Draw(l)
    width = max(d.textlength(t, font=f) for t in s.split("\n"))
    assert width <= W - 100, (s, width)
    d.multiline_text((x, y), s, font=f, fill=col, anchor=anchor, align="center" if anchor[0] == "m" else "left", spacing=size * .22)
    if a < 1: l.putalpha(l.getchannel("A").point(lambda v: int(v * a)))
    im.paste(l, (0, 0), l)
R = json.load(open(root / "out/results.json")); g = lambda h: next(r for r in R if r["head"] == h and r["F"] == 1 and r["strong"] == 1)["touch"]
shade = Image.new("RGBA", (W, H)); sd = ImageDraw.Draw(shade)
for y in range(H): sd.line((0, y, W, y), fill=(6, 9, 14, int(max(190 * max(0, 1 - y / 720), 215 * max(0, (y - 1300) / 620)))))
def shot(name, i):
    im = Image.open(root / f"out/frames/{name}/{i:04d}.jpg").convert("RGB"); im.paste(shade, (0, 0), shade); return im
def hook(i):
    src = Image.open(root / f"out/frames/hook/{i:04d}.jpg").convert("RGB"); im = Image.new("RGB", (W, H)); im.paste(src, (0, 230))
    im.paste(src.crop((0, 0, W, 1)).resize((W, 230)), (0, 0)); im.paste(shade, (0, 0), shade); text(im, 130, "Can a toothbrush\nsand 3D prints?", 104, w=800)
    text(im, 1660, "Philips Sonicare + one printed part", 50, INK2, ease((i - 15) / 10), 500); return im
def flat(i):
    im = shot("flat", i); text(im, 125, "A flat pad?", 104, w=800)
    text(im, 262, "The shaft twists, so the pad rocks\nfrom edge to edge.", 52, INK2, ease((i - 12) / 10), 500)
    text(im, 1440, "Strong motor: it hammers.\nWeak motor: it stalls.", 60, a=ease((i - 60) / 10))
    text(im, 1650, "True 11° swing, slowed about 130 times", 38, INK2, 1, 500); return im
def rnd(i):
    im = shot("round", i); text(im, 125, "Make it a cone.", 104, w=800)
    text(im, 262, "Centred on the shaft, it slides\nand never lifts off.", 52, INK2, ease((i - 12) / 10), 500)
    text(im, 1440, "Side for faces and curves.\nTip for tight spots.", 60, a=ease((i - 50) / 10))
    text(im, 1650, "True 11° swing, slowed about 130 times", 38, INK2, 1, 500); return im
def chart(i):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im); x0, x1 = 100, 860
    text(im, 260, "Time touching the print", 76, w=800); text(im, 365, "Simulated, 1 N push, strong motor", 44, INK2, 1, 500)
    for v in (0, 50, 100):
        x = x0 + (x1 - x0) * v / 100; d.line((x, 500, x, 1080), fill=GRID, width=2); text(im, 1100, f"{v}%", 36, INK2, 1, 500, x)
    for k, (n, h) in enumerate((("Flat pad", "flat"), ("Printed cone", "cone"), ("Tip disc", "disc"))):
        y = 540 + 185 * k; v = g(h); e = ease((i - 8 - 6 * k) / 28); x = x0 + (x1 - x0) * v * e
        text(im, y, n, 46, w=600, x=x0 + 8, anchor="la")
        if x > x0 + 10: d.rounded_rectangle((x0, y + 64, x, y + 106), 8, fill=BLUE); d.rectangle((x0, y + 64, x0 + 9, y + 106), fill=BLUE)
        text(im, y + 60, f"{100 * v * e:.0f}%", 46, x=x + 18, anchor="la")
    a = ease((i - 50) / 12)
    text(im, 1270, "Press lightly", 76, a=a, w=800)
    text(im, 1375, "The cone stalls somewhere between\n80 g and 500 g of push, depending\non how strong your handle is.", 48, INK2, a, 500); return im
def build(i):
    im = shot("build", i); text(im, 130, "All printed", 104, w=800)
    ImageDraw.Draw(im).rounded_rectangle((50, 1520, W - 50, 1650), 28, fill=BG)
    st = [(0, "1. Check the metal shaft size"), (50, "2. Print the head in one piece"), (104, "3. Push it on. No glue."), (127, "4. Stick on P400 sandpaper"), (158, "Buzz.")]
    f0, s = [t for t in st if i >= t[0]][-1]; text(im, 1552, s, 56, a=ease((i - f0) / 8)); return im
def end(i):
    im = Image.new("RGB", (W, H), BG); text(im, 470, "Would it work?", 104, w=800)
    text(im, 640, "For light finishing,\nthe simulation says yes.", 64, a=ease((i - 8) / 10), w=600)
    text(im, 860, "This design has not been\nprinted or tested yet.", 52, INK2, ease((i - 22) / 10), 500)
    text(im, 1130, "Files + simulation", 52, a=ease((i - 34) / 10)); text(im, 1210, URL, 50, a=ease((i - 34) / 10), w=700)
    text(im, 1510, "Inspired by @Co_ben_'s OneBlade sander\nShaft size from mirabatek's model\nUnofficial. Not affiliated with Philips.", 36, INK2, 1, 500); return im
seq = [(hook, 96), (flat, 165), (rnd, 135), (chart, 120), (build, 190), (end, 105)]
idx = [(fn, i) for fn, n in seq for i in range(n)]
def frame(k): fn, i = idx[k]; return fn(i)
if __name__ == "__main__":
    if only:
        s = Image.new("RGB", (360 * len(only), 640))
        for j, k in enumerate(only): s.paste(frame(k).resize((360, 640)), (360 * j, 0))
        s.save(root / "out/test.png"); sys.exit()
    sr = 44100; T = len(idx) / FPS; t = np.arange(int(T * sr)) / sr; a = np.zeros_like(t)
    chords = [(110, 220, 277.2, 329.6), (92.5, 185, 220, 277.2), (73.4, 146.8, 220, 293.7), (82.4, 164.8, 207.7, 246.9)]
    for n in range(math.ceil(T / 2)):
        m = (t >= 2 * n) & (t < 2 * n + 2.0); u = t[m] - 2 * n; env = np.minimum(1, u / .08) * np.minimum(1, (2 - u) / .15)
        for f in chords[n % 4]: a[m] += .05 * np.sin(2 * np.pi * f * u) * env
    for n in range(int(T * 2)):
        m = (t >= n / 2) & (t < n / 2 + .4); u = t[m] - n / 2
        a[m] += .16 * np.sin(2 * np.pi * (48 * u + 5 * (1 - np.exp(-u * 30)))) * np.exp(-u * 11)
        a[m] += .06 * np.sin(2 * np.pi * chords[(n // 4) % 4][1 + n % 3] * 2 * u) * np.exp(-u * 8)
    pos = 0
    for fn, n in seq:                                     # quiet 260 Hz brush buzz while a tool is moving
        if fn in (hook, flat, rnd):
            m = (t >= pos / FPS + .3) & (t < (pos + n) / FPS); u = t[m]; a[m] += .022 * np.sign(np.sin(2 * np.pi * 259 * u)) * np.minimum(1, (u - u[0]) / .2) * np.minimum(1, (u[-1] - u) / .1)
        pos += n
    a *= np.minimum(1, (T - t) / 1.2) * .8 / abs(a).max()
    with wave.open(str(root / "out/a.wav"), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((a * 32767).astype("<i2").tobytes())
    from multiprocessing import Pool
    p = subprocess.Popen([FF, "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", str(root / "out/a.wav"),
        "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-threads", "2", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "-shortest", str(root / "docs/toothbrush-sander.mp4")], stdin=subprocess.PIPE)
    with Pool(3) as pool:
        for im in pool.imap(frame, range(len(idx)), 8): p.stdin.write(im.tobytes())
    p.stdin.close(); sys.exit(p.wait())
