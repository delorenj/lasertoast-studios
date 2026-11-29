#!/usr/bin/env python3
"""Lasertoast bumper v2 beat: a derpy upside-down alien peeks in from the top edge.

The original bumper's HTML/JS source is not on this machine, so this is a
compositing pass: it decodes the existing 4.0 s / 60 fps export frame by frame,
draws the alien (flat vector shapes, 4x supersampled) into a small patch near
where the beam enters, and re-encodes. All original timings are untouched.

Measured beam timings in the original (pink-pixel scan per frame):
  miss shot   frames 23-34  (0.383-0.567 s), enters left edge at y~334-373
  main beam   frames 53-151 (0.883-2.517 s), enters top edge at x~312-333,
              top crossing wanders x~230-527 while scribbling the toast
  beam off    frame 152 (2.533 s)

Usage:
  python3 bumper-alien-v1.py "Lasertoast Studios — logo bumper.mp4" bumper-alien-v1.mp4
"""
import math
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

W, H, FPS = 1920, 1080, 60
SS = 4  # supersample factor

# palette (tokens.json)
CRUMB = (23, 18, 14)
INK = (255, 246, 224)
LASER = (255, 46, 136)
SLIME = (124, 255, 79)
SKIN = (150, 138, 176)      # muted purple-grey: present, not shouting
SKIN_DARK = (112, 102, 138)

# patch placed at the top-left, left of the main beam's entry (x~312) and
# clear of the wordmark (x >= ~480)
PX, PY, PW, PH = 70, 0, 220, 150
ANCHOR_X = 165 - PX  # head centre x inside the patch

# choreography (seconds)
T_IN0, T_IN1 = 0.25, 0.36
T_OUT0, T_OUT1 = 3.05, 3.30
HEAD_H = 92  # px; ~8.5% of frame height


def ease_out_back(t, s=1.6):
    t -= 1
    return t * t * ((s + 1) * t + s) + 1


def ease_in_back(t, s=1.4):
    return t * t * ((s + 1) * t - s)


def smooth(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


def noise(t, seed, rate):
    # cheap smooth pseudo-noise: sum of incommensurate sines
    return (math.sin(t * rate * 1.0 + seed * 1.7)
            + 0.6 * math.sin(t * rate * 2.31 + seed * 4.1)
            + 0.35 * math.sin(t * rate * 4.73 + seed * 0.3)) / 1.95


def state(t):
    """Return pose dict for time t, or None when hidden."""
    if t < T_IN0 or t > T_OUT1:
        return None
    # vertical drop: head centre y (head is upside down; chin sits above the edge)
    full_y = 40
    hidden_y = -HEAD_H - 30
    if t < T_IN1:
        k = ease_out_back((t - T_IN0) / (T_IN1 - T_IN0))
        y = hidden_y + (full_y - hidden_y) * k
    elif t > T_OUT0:
        k = ease_in_back((t - T_OUT0) / (T_OUT1 - T_OUT0))
        y = full_y + (hidden_y - full_y) * k
    else:
        y = full_y

    tilt = 0.0
    bob = 0.0
    tongue = 0.0
    blink = 0.0  # 0 open, 1 closed
    happy = 0.0
    # pupil offsets (unit-ish, scaled by eye radius later)
    lp = [0.0, 0.0]
    rp = [0.0, 0.0]

    if t < 0.36:  # arriving: eyes wide, looking down at the logo
        lp = [0.3, 0.5]
        rp = [-0.2, 0.5]
    elif t < 0.58:  # miss shot: jitter
        j = 0.45
        lp = [0.3 + j * noise(t, 1, 90), 0.5 + j * noise(t, 2, 83)]
        rp = [-0.2 + j * noise(t, 3, 97), 0.5 + j * noise(t, 4, 77)]
    elif t < 0.88:  # confused: tilt, pupils drift apart
        k = smooth((t - 0.58) / 0.22)
        tilt = -16 * k
        lp = [0.3 - 0.95 * k, 0.5 - 0.2 * k]
        rp = [-0.2 + 0.95 * k, 0.5 + 0.25 * k]
    elif t < 2.52:  # firing: wobble, tongue out, bob with the scribble
        k = smooth((t - 0.88) / 0.12)
        tilt = -16 * (1 - k) + 5 * math.sin(t * 2 * math.pi * 3.0) * k
        bob = 4.0 * math.sin(t * 2 * math.pi * 6.0) * k
        tongue = smooth((t - 0.9) / 0.15)
        lp = [-0.15 + 0.6 * noise(t, 5, 14), 0.55 + 0.35 * noise(t, 6, 11)]
        rp = [0.35 + 0.6 * noise(t, 7, 17), 0.45 + 0.35 * noise(t, 8, 9)]
    else:  # done: tongue in, pleased blink, retract
        tongue = 1 - smooth((t - 2.52) / 0.12)
        tilt = 4 * (1 - smooth((t - 2.52) / 0.2))
        lp = [0.15, 0.35]
        rp = [-0.15, 0.35]
        if 2.68 <= t < 2.78:
            blink = smooth((t - 2.68) / 0.05) if t < 2.73 else 1 - smooth((t - 2.73) / 0.05)
        if 2.78 <= t <= T_OUT1:
            happy = smooth((t - 2.78) / 0.08)  # ^^ squint
    return dict(y=y + bob, tilt=tilt, tongue=tongue, blink=blink, happy=happy, lp=lp, rp=rp)


def draw_alien(s, t):
    """Draw the alien upright in its own canvas, then flip it upside down."""
    S = SS
    cw, ch = 200 * S, 220 * S
    img = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx = cw // 2
    ow = 4 * S  # outline width, ~ toast outline weight
    # Upright layout (before flip): antennae top, head, mouth bottom.
    head_top = 50 * S
    head_bot = head_top + HEAD_H * S
    hw = 44 * S
    # antennae (upright: point up; after flip: point down)
    for side, lean, ln in ((-1, -0.5, 40), (1, 0.6, 34)):
        bx = cx + side * 16 * S
        by = head_top + 12 * S
        wob = 3 * math.sin(t * 9 + side)
        tx = bx + (lean * ln + wob) * S
        ty = by - ln * S
        d.line([(bx, by), (tx, ty)], fill=CRUMB, width=ow + 2 * S)
        d.line([(bx, by), (tx, ty)], fill=SKIN, width=4 * S)
        r = 7 * S
        d.ellipse([tx - r, ty - r, tx + r, ty + r], fill=SLIME, outline=CRUMB, width=3 * S)
    # head: wide dome, slightly lopsided
    # wide cranium + narrower jaw (classic alien bulb), outlined as one shape
    cran = [cx - 50 * S, head_top, cx + 53 * S, head_top + 68 * S]
    jaw = [cx - 30 * S, head_top + 28 * S, cx + 28 * S, head_bot]
    for box in (cran, jaw):
        d.ellipse([box[0] - ow, box[1] - ow, box[2] + ow, box[3] + ow], fill=CRUMB)
    for box in (cran, jaw):
        d.ellipse(box, fill=SKIN)
    # eyes: mismatched googly eyes
    eyes = [  # (centre x, centre y, radius, pupil offsets)
        (cx - 17 * S, head_top + 34 * S, 19 * S, s["lp"]),
        (cx + 19 * S, head_top + 38 * S, 12 * S, s["rp"]),
    ]
    for ex, ey, er, (px, py) in eyes:
        if s["happy"] > 0.5:
            # pleased "^" squint in the alien's own frame (reads as "u" on screen once flipped)
            d.arc([ex - er, ey - er * 0.6, ex + er, ey + er * 0.9], 200, 340, fill=CRUMB, width=4 * S)
            continue
        d.ellipse([ex - er, ey - er, ex + er, ey + er], fill=INK, outline=CRUMB, width=3 * S)
        pr = er * 0.48
        lim = er - pr - 2 * S
        mag = math.hypot(px, py)
        if mag > 1:
            px, py = px / mag, py / mag
        # pupils are specified in final (upside-down) space; flip signs for upright drawing
        qx, qy = ex - px * lim, ey - py * lim
        d.ellipse([qx - pr, qy - pr, qx + pr, qy + pr], fill=CRUMB)
        d.ellipse([qx - pr * 0.35 - pr * 0.25, qy - pr * 0.6, qx - pr * 0.25 + pr * 0.15, qy - pr * 0.2], fill=INK)
        if s["blink"] > 0:
            lid = ey - er + 2 * er * s["blink"]
            d.rectangle([ex - er, ey - er, ex + er, lid], fill=SKIN)
            d.ellipse([ex - er, ey - er, ex + er, ey + er], outline=CRUMB, width=3 * S)
    # mouth: lopsided grin near the chin (ends up hidden-ish near the top edge)
    my = head_top + 74 * S
    d.arc([cx - 16 * S, my - 10 * S, cx + 12 * S, my + 8 * S], 20, 160, fill=CRUMB, width=4 * S)
    if s["tongue"] > 0:
        tl = 14 * S * s["tongue"]
        tx = cx + 8 * S  # lolls out the corner of the grin
        d.rounded_rectangle([tx - 6 * S, my + 1 * S, tx + 6 * S, my + 4 * S + tl], radius=6 * S,
                            fill=LASER, outline=CRUMB, width=3 * S)
    # flip upside down, then apply tilt
    img = img.rotate(180 + s["tilt"], resample=Image.BICUBIC, center=(cx, head_top + HEAD_H * S // 2))
    return img, cx, head_top + HEAD_H * S // 2


def render_patch(t):
    s = state(t)
    if s is None:
        return None
    S = SS
    canvas = Image.new("RGBA", (PW * S, PH * S), (0, 0, 0, 0))
    alien, ax, ay = draw_alien(s, t)
    # head centre lands at (ANCHOR_X, s["y"]) in patch space
    ox = int(ANCHOR_X * S - ax)
    oy = int(s["y"] * S - ay)
    canvas.paste(alien, (ox, oy), alien)
    return np.asarray(canvas.resize((PW, PH), Image.LANCZOS)).astype(np.float32) / 255.0


def main(src, dst):
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                           stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                            "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow",
                            "-crf", "16", "-pix_fmt", "yuv420p", "-movflags", "+faststart", dst],
                           stdin=subprocess.PIPE)
    n = 0
    while True:
        buf = dec.stdout.read(W * H * 3)
        if len(buf) < W * H * 3:
            break
        frame = np.frombuffer(buf, np.uint8).reshape(H, W, 3).copy()
        patch = render_patch(n / FPS)
        if patch is not None:
            a = patch[..., 3:4]
            region = frame[PY:PY + PH, PX:PX + PW].astype(np.float32) / 255.0
            out = patch[..., :3] * a + region * (1 - a)
            frame[PY:PY + PH, PX:PX + PW] = (out * 255 + 0.5).astype(np.uint8)
        enc.stdin.write(frame.tobytes())
        n += 1
    enc.stdin.close()
    enc.wait()
    dec.wait()
    print(f"wrote {n} frames -> {dst}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
