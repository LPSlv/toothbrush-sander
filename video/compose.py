"""Puts short captions on the rendered shots. python video/compose.py FFMPEG FONT [frame ...]"""
import pathlib, subprocess, sys
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont
root = pathlib.Path(__file__).resolve().parents[1]; FF, FONT = sys.argv[1:3]
W, H, FPS = 1080, 1920, 30
def font(s, w):
    f = ImageFont.truetype(FONT, s); f.set_variation_by_axes([w if b"eight" in a["name"] else a["default"] for a in f.get_variation_axes()]); return f
BIG, SMALL = font(60, 600), font(40, 400)
# shot, first frame, last frame, captions by frame
SEQ = [("hook", 0, 96, [(0, "Sanding head for a Sonicare")]),
       ("flat", 12, 115, [(0, "A flat pad rocks on its edges")]),
       ("round", 12, 115, [(0, "A cone stays in contact")]),
       ("build", 50, 190, [(0, "One printed part"), (104, "Pushes onto the shaft"), (127, "P400 sandpaper")]),
       ("end", 0, 75, [])]
idx = [(k, i) for k, s in enumerate(SEQ) for i in range(s[1], s[2])]
def frame(n):
    k, i = idx[n]; name, _, _, caps = SEQ[k]
    if name == "end":
        im = Image.new("RGB", (W, H), "#0d1117"); d = ImageDraw.Draw(im)
        d.text((80, 860), "lpslv.github.io/toothbrush-sander", font=font(52, 600), fill="white")
        d.text((80, 950), "Simulated, not tested yet.\nIdea: @Co_ben_   Shaft size: mirabatek", font=SMALL, fill="#aab2bd", spacing=14); return im
    im = Image.open(root / f"out/frames/{name}/{i:04d}.jpg").convert("RGB"); d = ImageDraw.Draw(im)
    d.text((80, 220), [t for f, t in caps if i >= f][-1], font=BIG, fill="white")
    if name in ("flat", "round"): d.text((80, 305), "Slowed about 130 times", font=SMALL, fill="#c4cbd4")
    return im
if __name__ == "__main__":
    if sys.argv[3:]:
        s = Image.new("RGB", (300 * len(sys.argv[3:]), 533))
        for j, n in enumerate(sys.argv[3:]): s.paste(frame(int(n)).resize((300, 533)), (300 * j, 0))
        s.save(root / "out/test.png"); sys.exit()
    p = subprocess.Popen([FF, "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "18",
                          "-threads", "2", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(root / "docs/toothbrush-sander.mp4")], stdin=subprocess.PIPE)
    with Pool(3) as pool:
        for im in pool.imap(frame, range(len(idx)), 8): p.stdin.write(im.tobytes())
    p.stdin.close(); sys.exit(p.wait())
