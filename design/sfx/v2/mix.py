"""Bumper SFX v2: every sound comes from the Serum renders in ../renders.

The tear and the sizzle are driven by the beam tip's measured motion
(beam.json, one record per video frame at 60 fps): tip speed sets grain
density, level and brightness; direction reversals during the scribble fire
spit clusters; the tip's x position sets the pan.

usage: python mix.py <beam.json> <out.wav> [v2b]

v2b uses tom's second Serum pass (paper_tear_v2, sizzle_v2_fry,
sizzle_v2_crackle). Those renders already move, so v2b fits the tear gesture
to each letter crossing instead of building it from grains, and lets the
crackle stem carry the sizzle instead of synthetic Poisson crackles.
"""
import json, sys, pathlib
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

SR = 48000
DUR = 4.0
FPS = 60
HERE = pathlib.Path(__file__).resolve().parent
R = HERE.parent / "renders"
rng = np.random.default_rng(7)
beam = json.loads(pathlib.Path(sys.argv[1]).read_text())
V2B = len(sys.argv) > 3 and sys.argv[3] == "v2b"
out = np.zeros((int(SR * DUR), 2))


def load(name):
    sr, x = wavfile.read(R / f"{name}.wav")
    assert sr == SR
    x = x.astype(np.float64)
    x /= {np.dtype("int16"): 2**15, np.dtype("int32"): 2**31}.get(np.dtype(wavfile.read(R / f"{name}.wav")[1].dtype), 1.0)
    return x if x.ndim == 2 else np.stack([x, x], 1)


S = {n: load(n) for n in ["laser_zap", "laser_hum", "ching", "paper_tear", "sizzle_fry", "sizzle_crackle", "sizzle_crackle_s2"]}
if V2B:
    S.update({n: load(n) for n in ["paper_tear_v2", "sizzle_v2_fry", "sizzle_v2_crackle"]})
db = lambda d: 10 ** (d / 20)


def trim(x, t0, t1, fade_in=0.002, fade_out=0.02):
    y = x[int(t0 * SR):int(t1 * SR)].copy()
    n = len(y)
    fi, fo = min(n, int(fade_in * SR)), min(n, int(fade_out * SR))
    if fi: y[:fi] *= np.linspace(0, 1, fi)[:, None]
    if fo: y[-fo:] *= np.linspace(1, 0, fo)[:, None]
    return y


def resample(x, rate):
    """Varispeed: rate>1 is higher and shorter. rate may be an array (per output sample)."""
    if np.isscalar(rate):
        idx = np.arange(0, len(x) - 1, rate)
    else:
        idx = np.cumsum(rate)
        idx = idx[idx < len(x) - 1]
    i0 = idx.astype(int)
    fr = (idx - i0)[:, None]
    return x[i0] * (1 - fr) + x[i0 + 1] * fr


def place(x, t, gain_db=0.0, pan=0.0):
    i = int(round(t * SR))
    if i >= len(out): return
    x = x[: len(out) - i] * db(gain_db)
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    out[i:i + len(x), 0] += x[:, 0] * l * np.sqrt(2)
    out[i:i + len(x), 1] += x[:, 1] * r * np.sqrt(2)


def filt(x, kind, f, order=2):
    return sosfilt(butter(order, f, kind, fs=SR, output="sos"), x, axis=0)


pan_of = lambda x: float(np.clip((x - 960) / 960, -1, 1)) * 0.7

# ---- beam motion, per audio sample --------------------------------------
tips = np.full((240, 2), np.nan)
for r in beam:
    if r.get("tip"): tips[r["f"]] = r["tip"]
frame_t = np.arange(240) / FPS
vel = np.gradient(tips, axis=0) * FPS                                # px/s
speed = np.hypot(vel[:, 0], vel[:, 1])
ts = np.arange(len(out)) / SR
def per_sample(arr):
    ok = ~np.isnan(arr)
    return np.interp(ts, frame_t[ok], arr[ok])
spd = per_sample(speed)
tipx = per_sample(tips[:, 0])

# =========================================================================
# 1. the alien
# peek in (0.06-0.32): a rising "bwoop" (reversed zap, varispeed up)
bwoop = resample(S["laser_zap"][::-1][-int(0.17 * SR):], np.linspace(0.9, 2.4, int(0.2 * SR)))
place(trim(bwoop, 0, 0.2, 0.01, 0.03), 0.08, -7, -0.55)
# overshoot landing (0.30): low wobbly boing from the ching
wob = 0.42 * (1 + 0.12 * np.sin(2 * np.pi * 16 * np.arange(int(0.5 * SR)) / SR))
place(trim(resample(S["ching"], wob), 0, 0.26, 0.001, 0.12), 0.29, -8, -0.55)
# charge-up whine before each shot: hum, pitch sweeping up over 85 ms
for t0 in (0.30, 0.80):
    sweep = np.linspace(0.8, 2.6, int(0.09 * SR))
    place(trim(resample(S["laser_hum"][int(0.05 * SR):], sweep), 0, 0.085, 0.01, 0.006), t0, -19, -0.45)
# "huh?" after the miss (0.62-0.86): warbly hum with a rising question inflection
n = int(0.26 * SR)
q = np.linspace(0.55, 0.95, n) ** 1.6 * (1 + 0.05 * np.sin(2 * np.pi * 11 * np.arange(n) / SR))
place(trim(resample(S["laser_hum"][int(0.05 * SR):], q), 0, 0.22, 0.02, 0.06), 0.62, -14, -0.6)
# gun goes limp after cutoff: sad falling "bwoooo"
n = int(0.5 * SR)
place(trim(resample(S["laser_hum"][int(0.05 * SR):], np.linspace(1.1, 0.35, n)), 0, 0.42, 0.02, 0.15), 2.56, -16, -0.5)
# slow dumb blink
place(trim(resample(S["ching"], 2.2), 0, 0.05, 0.001, 0.03), 2.97, -26, -0.6)
# zip out (3.32): fast falling "fwip"
place(trim(resample(S["laser_zap"], 1.9), 0, 0.09, 0.001, 0.02), 3.33, -3, -0.5)

# =========================================================================
# 2. the laser: zaps, hum while it burns, ching where it cuts the background
place(trim(S["laser_zap"], 0, 0.18, 0, 0.045), 0.383, 0, -0.5)
place(trim(S["laser_hum"], 0, 0.20, 0.01, 0.04), 0.40, -11, -0.5)
place(trim(S["ching"], 0, 0.9, 0, 0.05), 0.383, -3, -0.55)
place(trim(S["laser_zap"], 0, 0.18, 0, 0.045), 0.883, 0, -0.45)
place(trim(S["laser_hum"], 0, 1.65, 0.01, 0.04), 0.90, -11, -0.2)
place(trim(S["ching"], 0, 0.3, 0, 0.05), 0.883, -8, -0.45)
place(trim(S["ching"], 0, 0.25, 0, 0.05), 1.167, -17, -0.4)

# =========================================================================
# 3. tears: fibre-snap grains whose density, level and pitch follow tip speed
tear_src = S["paper_tear"][: int(0.36 * SR)]
crk = S["sizzle_crackle"]
crk_env = np.abs(crk).max(1)
pops = np.nonzero((crk_env[1:] > 0.05) & (crk_env[:-1] <= 0.05))[0]           # onsets of each crackle pop


def grain(src, at, length):
    a = int(at * SR) if at < 50 else int(at)
    g = src[a:a + int(length * SR)].copy()
    g *= np.hanning(len(g) * 2)[len(g):, None] if len(g) > 4 else 1
    return g


def tear(t0, t1, gain):
    seg = (ts >= t0) & (ts < t1)
    v = spd[seg]
    vn = np.clip(v / 1400, 0.25, 1.6)
    # body: continuous ripped-noise from the tear render, varispeed by speed
    body = resample(np.tile(tear_src, (3, 1)), 0.8 + 0.6 * vn)
    body = body[: seg.sum()]
    env = np.ones(len(body))
    a, rel = int(0.004 * SR), int(0.03 * SR)
    env[:a] = np.linspace(0, 1, a)
    env *= (0.5 + 0.5 * vn / vn.max())
    body = filt(body * env[:, None], "highpass", 1500)
    tail = trim(np.tile(tear_src, (2, 1)), 0.1, 0.1 + 0.03, 0, 0.03)
    place(np.concatenate([body, tail * env[-1]]), t0, gain, pan_of(tipx[seg].mean()))
    # fibres: grains at a rate that follows speed
    t = t0
    while t < t1:
        i = int(t * SR)
        rate = 250 + 450 * np.clip(spd[i] / 1400, 0, 1.6)
        g = grain(crk, pops[rng.integers(len(pops))], rng.uniform(0.003, 0.008))
        g = resample(g, rng.uniform(1.0, 1.8))
        place(g, t, gain - 4 + rng.uniform(-5, 2), pan_of(tipx[i]) + rng.uniform(-0.1, 0.1))
        t += rng.exponential(1 / rate)
    # the final snap as the beam exits the letter
    place(filt(grain(tear_src, 0.02, 0.025), "highpass", 2500), t1 - 0.004, gain + 1, pan_of(tipx[int(t1 * SR)]))


def tear_v2b(t0, t1, gain):
    """One Serum rip gesture per letter, fitted to the crossing and shaped by tip speed."""
    seg = (ts >= t0) & (ts < t1)
    vn = np.clip(spd[seg] / 1400, 0.25, 1.6)
    src = S["paper_tear_v2"][: int(0.17 * SR)]
    rate = 0.13 / (t1 - t0) * (0.85 + 0.15 * vn.mean())            # faster beam: shorter, brighter rip
    body = resample(src, rate)
    vb = np.interp(np.linspace(0, 1, len(body)), np.linspace(0, 1, len(vn)), vn)
    body = body * (0.55 + 0.45 * vb / vn.max())[:, None]
    place(body, t0, gain, pan_of(tipx[seg].mean()))
    # a light dusting of fibre grains only; the render already crackles
    t = t0
    while t < t1:
        i = int(t * SR)
        g = grain(crk, pops[rng.integers(len(pops))], rng.uniform(0.003, 0.006))
        place(resample(g, rng.uniform(1.2, 1.8)), t, gain - 14 + rng.uniform(-4, 2), pan_of(tipx[i]))
        t += rng.exponential(1 / (60 + 120 * np.clip(spd[i] / 1400, 0, 1.6)))
    place(filt(grain(S["paper_tear_v2"], 0.0, 0.025), "highpass", 2500), t1 - 0.004, gain - 3, pan_of(tipx[int(t1 * SR)]))


if V2B:
    tear_v2b(1.083, 1.167, TEAR_DB := 14.5)
    tear_v2b(1.233, 1.317, TEAR_DB - 1)
else:
    tear(1.083, 1.167, 13)      # L
    tear(1.233, 1.317, 12)      # A (faster beam: denser, brighter)

# =========================================================================
# 4. sizzle on the bread, 1.333-2.533, driven by the scribble
t0, t1 = 1.333, 2.533
seg = (ts >= t0) & (ts < t1)
v = spd[seg]
vn = np.clip(v / 1800, 0, 1.4)
vn = np.convolve(vn, np.ones(480) / 480, mode="same")                # 10 ms smoothing
fry = (S["sizzle_v2_fry"][int(0.1 * SR): int(0.1 * SR) + seg.sum()] if V2B
       else S["sizzle_fry"][int(0.25 * SR): int(0.25 * SR) + seg.sum()])
bright = filt(fry, "highpass", 6000)
env = 0.45 + 0.55 * vn
a, rel = int(0.01 * SR), int(0.04 * SR)
env[:a] *= np.linspace(0, 1, a); env[-rel:] *= np.linspace(1, 0, rel)
# the bread chars: the bed darkens over the last 0.6 s
dark = np.clip((ts[seg] - 1.9) / 0.6, 0, 1)[:, None]
bed = (fry * (1 - 0.5 * dark) + bright * (0.6 * vn[:, None]) * (1 - dark)) * env[:, None]
if V2B:
    place(bed, t0, -2, 0)
    ck = S["sizzle_v2_crackle"][int(0.03 * SR): int(0.03 * SR) + seg.sum()]
    ck = ck * ((0.6 + 0.4 * vn) * env / env.max())[:, None]
    # pan the stem with the tip so its own bursts track the scribble
    pan = np.clip((tipx[seg] - 960) / 960, -1, 1) * 0.7
    l, r = np.cos((pan + 1) * np.pi / 4) * np.sqrt(2), np.sin((pan + 1) * np.pi / 4) * np.sqrt(2)
    place(ck * np.stack([l, r], 1), t0, 19, 0)
else:
    place(bed, t0, -9, 0)
    s2 = S["sizzle_crackle_s2"][int(0.3 * SR): int(0.3 * SR) + seg.sum()] * env[:, None]
    place(s2, t0, 22, 0.1)
# crackles: Poisson, rate follows speed; pan follows the tip (v2 only)
t = t1 if V2B else t0
while t < t1:
    i = int(t * SR)
    rate = 22 + 70 * np.clip(spd[i] / 1800, 0, 1.4)
    g = grain(crk, pops[rng.integers(len(pops))], rng.uniform(0.004, 0.012))
    g = resample(g, rng.uniform(0.6, 1.4))
    place(g, t, 12 + rng.uniform(-8, 3), pan_of(tipx[i]) + rng.uniform(-0.15, 0.15))
    t += rng.exponential(1 / rate)
# spits where the scribble reverses direction
ang = np.degrees(np.arctan2(vel[:, 1], vel[:, 0]))
spits = []
for f in range(81, 151):
    if np.isnan(ang[f]) or np.isnan(ang[f - 2]) or speed[f] < 300: continue
    turn = abs((ang[f] - ang[f - 2] + 180) % 360 - 180)
    if turn > 110 and (not spits or f - spits[-1] > 4): spits.append(f)
for f in spits:
    for k in range(rng.integers(3, 6)):
        g = grain(crk, pops[rng.integers(len(pops))], rng.uniform(0.006, 0.014))
        place(resample(g, rng.uniform(0.5, 0.9)), f / FPS + k * rng.uniform(0.006, 0.02), (11 if V2B else 15) + rng.uniform(-3, 2), pan_of(tips[f, 0]))
# embers after the beam: sparse, fading
t = 2.55
while t < 2.95:
    g = grain(crk, pops[rng.integers(len(pops))], rng.uniform(0.003, 0.008))
    place(resample(g, rng.uniform(0.8, 1.3)), t, (0 if V2B else 4) - 30 * (t - 2.55), 0)
    t += rng.exponential(1 / 18)

# =========================================================================
# 5. cutoff click + muzzle puff, logo settles
place(trim(resample(S["laser_zap"], 3.0), 0, 0.02, 0, 0.01), 2.533, -8, -0.1)
place(filt(trim(S["sizzle_fry"], 0.3, 0.55, 0.02, 0.18), "lowpass", 1200), 2.535, -10, -0.4)
place(filt(trim(resample(S["ching"], 0.16), 0, 0.12, 0.001, 0.08), "lowpass", 400), 2.88, -4, 0)

# =========================================================================
peak = np.abs(out).max()
print(f"pre-limit peak {20*np.log10(peak):.1f} dBFS; spits at {[round(f/60,3) for f in spits]}")
wavfile.write(sys.argv[2], SR, out.astype(np.float32))
