import numpy as np, json, subprocess, wave
SR = 44100
tl = json.load(open("/home/claude/timeline.json"))
TOTAL = tl["total"]; N = int(TOTAL * SR) + SR
ss = {int(k): v for k, v in tl["sent_start"].items()}
rng = np.random.default_rng(1)
def seg(a, b): return int(a * SR), min(int(b * SR), N)
def lp(x, a):  # one-pole lowpass
    from scipy.signal import lfilter
    return lfilter([1 - a], [1, -a], x)
from scipy.signal import butter, sosfilt
def band(x, lo, hi): return sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x)
def low(x, f): return sosfilt(butter(2, f, btype="low", fs=SR, output="sos"), x)
def fade(x, fi=0.5, fo=0.5):
    n = len(x); a = np.ones(n)
    k = int(fi * SR); a[:k] = np.linspace(0, 1, k) if k < n else a[:k]
    k = int(fo * SR); a[-k:] = np.minimum(a[-k:], np.linspace(1, 0, k))
    return x * a
mix = np.zeros(N)
scenes = tl["scenes"]
def span(names):
    r = [(a, b) for n, a, b in scenes if n in names]
    return r
t = np.arange(N) / SR
# --- wind (whole video, louder outside/window/bed)
wind = low(rng.standard_normal(N), 500) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.11 * t) * np.sin(2 * np.pi * 0.037 * t + 1))
env = np.full(N, 0.25)
for a, b in span({"ext", "window", "bed", "monster", "choice"}):
    i, j = seg(a, b); env[i:j] = 1.0
env = low(env, 2)
mix += wind * env * 0.10
# --- fire crackle (interior, evening)
for a, b in span({"ded", "note", "slam", "alone", "cat"}):
    i, j = seg(a, b); n = j - i
    cr = np.zeros(n); idx = rng.integers(0, n, int((b - a) * 14))
    cr[idx] = rng.uniform(-1, 1, len(idx))
    cr = band(cr, 800, 6000) * 3 + low(rng.standard_normal(n), 200) * 0.25
    mix[i:j] += fade(cr, .3, .3) * 0.12
# --- door slam
i = int(ss[8] * SR - 0.05 * SR); k = int(0.6 * SR)
thump = low(rng.standard_normal(k), 150) * np.exp(-np.linspace(0, 9, k)) * 3 + np.sin(2 * np.pi * 55 * np.arange(k) / SR) * np.exp(-np.linspace(0, 7, k))
mix[i:i + k] += thump * 0.7
# --- card pops (whoosh) for rules and choice
def whoosh(at, g=0.15):
    k = int(0.35 * SR); w = band(rng.standard_normal(k), 400, 3000) * np.sin(np.linspace(0, np.pi, k)) ** 2
    i = int(at * SR); mix[i:i + k] += w * g
for (n, a, b) in scenes:
    if n in ("card1", "card2"):
        whoosh(a + 0.15); whoosh(a + 0.7)
    if n in ("rule1", "rule2"):
        whoosh(a, 0.25); whoosh(a + 1.5, 0.18)
        whoosh(ss[12] if n == "rule1" else ss[23], 0.18)
        # paper rustle on entry + pen scratching while words are written
        k = int(0.5 * SR); i0 = int(a * SR)
        mix[i0:i0 + k] += band(rng.standard_normal(k), 1500, 8000) * np.exp(-np.linspace(0, 5, k)) * 0.25
        i1, j1 = seg(a + 0.8, b - 0.3); nn = j1 - i1
        scr = band(rng.standard_normal(nn), 3000, 9000) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 5.5 * np.arange(nn) / SR)))
        mix[i1:j1] += fade(scr, .2, .2) * 0.035
whoosh(ss[34] - 0.1); whoosh(ss[35] - 0.1)
# --- clock ticking (night)
for a, b in span({"night"}):
    for tt in np.arange(a, b, 1.0):
        k = int(0.03 * SR); i = int(tt * SR)
        mix[i:i + k] += band(rng.standard_normal(k), 2000, 7000) * np.exp(-np.linspace(0, 8, k)) * 0.35
# --- radio static
for a, b in span({"radio", "radio_red", "radio2", "hook2"}):
    i, j = seg(a, b); n = j - i
    stc = band(rng.standard_normal(n), 1500, 5000)
    flick = 0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 3.3 * np.arange(n) / SR + rng.uniform(0, 3)))
    mix[i:j] += fade(stc * (0.4 + 0.6 * flick), .1, .4) * 0.05
    k = int(0.05 * SR); mix[i:i + k] += rng.uniform(-1, 1, k) * 0.2  # click
# --- snoring (bed)
for a, b in span({"bed"}):
    i, j = seg(a, b); n = j - i; tt = np.arange(n) / SR
    env_s = np.clip(np.sin(2 * np.pi * tt / 3.4), 0, 1) ** 2
    sn = low(rng.standard_normal(n), 300) * (1 + 0.6 * np.sin(2 * np.pi * 38 * tt)) * env_s
    mix[i:j] += fade(sn, .3, .3) * 0.22
# --- horror drone from midnight to end, swelling
a0 = [a for n, a, b in scenes if n == "night"][0]
i = int(a0 * SR); n = N - i; tt = np.arange(n) / SR
drone = (np.sin(2 * np.pi * 55 * tt) + 0.6 * np.sin(2 * np.pi * 55.7 * tt) + 0.4 * np.sin(2 * np.pi * 82.4 * tt) + 0.25 * np.sin(2 * np.pi * 116.5 * tt))
sw = np.clip(tt / (TOTAL - a0), 0, 1)
mix[i:] += fade(drone, 3, 2) * (0.03 + 0.06 * sw)
# heartbeat window->bed
for a, b in span({"window", "bed"}):
    for tt0 in np.arange(a, b, 0.85):
        for off, g in ((0, 1), (0.18, 0.7)):
            k = int(0.12 * SR); ii = int((tt0 + off) * SR)
            mix[ii:ii + k] += np.sin(2 * np.pi * 48 * np.arange(k) / SR) * np.exp(-np.linspace(0, 6, k)) * 0.18 * g
# --- monster stinger
am = [a for n, a, b in scenes if n == "monster"][0]
k = int(2.2 * SR); i = int(am * SR); tt = np.arange(k) / SR
st = (band(rng.standard_normal(k), 200, 6000) * np.exp(-tt * 2.2) * 1.2
      + sum(np.sin(2 * np.pi * f * tt) for f in (196, 207.7, 293.7, 311.1)) * 0.25 * np.exp(-tt * 1.2)
      + low(rng.standard_normal(k), 120) * np.exp(-tt * 4) * 2)
mix[i:i + k] += st * 0.35
# --- hook stinger on «рации»
ah = tl["sent_end"]["1"] - 0.65
k = int(1.4 * SR); i = int(ah * SR); tt = np.arange(k) / SR
mix[i:i + k] += (band(rng.standard_normal(k), 200, 6000) * np.exp(-tt * 3) + sum(np.sin(2 * np.pi * f * tt) for f in (196, 207.7, 293.7)) * 0.25 * np.exp(-tt * 1.5)) * 0.3
# --- choice: low pulse
ac = [a for n, a, b in scenes if n == "choice"][0]
for tt0 in np.arange(ac, TOTAL - 0.5, 1.2):
    k = int(0.5 * SR); ii = int(tt0 * SR)
    mix[ii:ii + k] += np.sin(2 * np.pi * 41 * np.arange(k) / SR) * np.exp(-np.linspace(0, 5, k)) * 0.25
mix = fade(mix[: int(TOTAL * SR)], 0.4, 1.5)
mix = np.tanh(mix * 1.2) * 0.8
st2 = np.stack([mix, mix], 1)
with wave.open("/home/claude/aud/sfx.wav", "w") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st2 * 32767).astype(np.int16).tobytes())
print("sfx ok", TOTAL)
