"""Render the alien overlay over the bumper.

usage: python render.py <frames_dir> <beam.json> <out_dir>
  frames_dir: p001.png..p240.png extracted from bumper-silent.mp4
  beam.json:  per-frame beam geometry (shot, c, m, tip)
Writes out_dir/overlay/oNNN.png (transparent) and out_dir/comp/cNNN.png.
"""
import json, sys, pathlib
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
frames, beam_path, out = map(pathlib.Path, sys.argv[1:4])
beam = json.loads(beam_path.read_text())
(out / "overlay").mkdir(parents=True, exist_ok=True)
(out / "comp").mkdir(parents=True, exist_ok=True)

SHELL = sorted(pathlib.Path.home().glob(".cache/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell"))[-1]
BG = np.array([22, 18, 13])

with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path=str(SHELL))
    pg = br.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
    pg.goto((HERE / "alien.html").as_uri())
    pg.evaluate("b => window.setBeam(b)", beam)
    for f in range(240):
        pg.evaluate(f"window.renderFrame({f})")
        pg.screenshot(path=str(out / "overlay" / f"o{f+1:03d}.png"), omit_background=True)
    br.close()

# The original miss beam comes in from the left edge; paint it out so the
# redrawn beam can come from the alien's gun instead.
for f in range(240):
    base = np.asarray(Image.open(frames / f"p{f+1:03d}.png").convert("RGB")).copy()
    r = beam[f]
    if 22 <= f <= 36:
        c, m = (r["c"], r["m"]) if r.get("shot") == 1 else (-178.6, 0.5138)
        tip = np.array(r.get("tip") or [293, 919], float)
        ys, xs = np.mgrid[250:1000, 0:420]
        perp = np.abs(xs - (m * ys + c)) / np.hypot(1, m)
        dtip = np.hypot(xs - tip[0], ys - tip[1])
        px = base[250:1000, 0:420].astype(int)
        pinkish = (px[..., 0] > 60) & (px[..., 0] > px[..., 1] + 25)
        creamy = (px[..., 0] > 150) & (px[..., 1] > 140) & (px[..., 2] > 120)
        kill = (perp < 9) & (dtip > 17) & (pinkish | creamy | (perp < 6.5))
        sub = base[250:1000, 0:420]
        sub[kill] = BG
    ov = Image.open(out / "overlay" / f"o{f+1:03d}.png").convert("RGBA")
    comp = Image.alpha_composite(Image.fromarray(base).convert("RGBA"), ov).convert("RGB")
    comp.save(out / "comp" / f"c{f+1:03d}.png")
print("ok", SHELL.parent.parent.name)
