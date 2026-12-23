"""Fades the edges of the rendered hero picture and writes the page and share images."""
import pathlib, numpy as np
from PIL import Image
root = pathlib.Path(__file__).resolve().parents[1]
a = np.asarray(Image.open(root / "out/hero.png").convert("RGBA")).astype(float); h, w = a.shape[:2]
s = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
a[..., 3] *= s((h - 1 - np.arange(h)) / (h * .32))[:, None] * s((w - 1 - np.arange(w)) / (w * .12))[None]
im = Image.fromarray(a.round().astype("uint8"), "RGBA"); im.save(root / "docs/hero.webp", quality=88, method=6)
b = Image.new("RGBA", (2400, 1256), "#e4e8e8"); b.alpha_composite(im, (0, 200)); b.convert("RGB").resize((1200, 628)).save(root / "docs/share.jpg", quality=90)
