"""Synthesizes music + SFX and mixes with voices. All sounds generated here (original, royalty-free)."""
import numpy as np, soundfile as sf, json
from scipy import signal
from scenes import VO, TOTAL
SR = 48000
N = int(TOTAL * SR)
rng = np.random.default_rng(1)
music = np.zeros(N); sfx = np.zeros(N); vox = np.zeros(N)

def tt(d): return np.arange(int(d * SR)) / SR
def put(buf, t0, x, g=1.0):
    i = int(t0 * SR)
    if i >= len(buf): return
    x = x[:len(buf) - i]
    buf[i:i + len(x)] += x * g
def env(n, a=0.005, r=None):
    e = np.ones(n); na = max(1, int(a * SR)); e[:na] = np.linspace(0, 1, na)
    if r: nr = min(n, int(r * SR)); e[-nr:] *= np.linspace(1, 0, nr)
    return e
def lp(x, f, o=2): b, a = signal.butter(o, f / (SR / 2), 'low'); return signal.lfilter(b, a, x)
def hp(x, f, o=2): b, a = signal.butter(o, f / (SR / 2), 'high'); return signal.lfilter(b, a, x)
def bp(x, f1, f2, o=2): b, a = signal.butter(o, [f1 / (SR / 2), f2 / (SR / 2)], 'band'); return signal.lfilter(b, a, x)
def noise(d): return rng.standard_normal(int(d * SR))
def midi(m): return 440 * 2 ** ((m - 69) / 12)

def pluck(f, d=0.9, bright=0.5):
    n = int(d * SR); p = max(2, int(SR / f)); buf = rng.uniform(-1, 1, p); out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % p]
        buf[i % p] = 0.5 * (buf[i % p] + buf[(i + 1) % p]) * (0.994 + 0.004 * bright)
    return out * env(n, 0.002, 0.05)
_pl = {}
def pl(m, d=0.9):
    k = (m, d)
    if k not in _pl: _pl[k] = pluck(midi(m), d)
    return _pl[k]
def xylo(m, d=0.5):
    t = tt(d); f = midi(m)
    return (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 3.9 * t) * np.exp(-t * 30)) * np.exp(-t * 7) * env(len(t), 0.002)
def clap():
    x = bp(noise(0.18), 900, 3500) * np.exp(-tt(0.18) * 28); return x * 0.8
def kick():
    t = tt(0.3); f = 110 * np.exp(-t * 18) + 45
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)
def saw(f, d):
    t = tt(d); return signal.sawtooth(2 * np.pi * f * t)
def sine(f, d): return np.sin(2 * np.pi * f * tt(d))
def sweep(f0, f1, d, kind='sin'):
    t = tt(d); f = np.geomspace(f0, f1, len(t)); ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) if kind == 'sin' else signal.sawtooth(ph)

# ------------------------------------------------ MUSIC
BPM = 124; beat = 60 / BPM
chords = [[60, 64, 67, 72], [55, 59, 62, 67], [57, 60, 64, 69], [53, 57, 60, 65]]  # C G Am F
melody = [76, 79, 81, 79, 76, 74, 72, 74, 76, 76, 79, 84, 81, 79, 76, None]
def theme(t0, t1, g=1.0):
    t = t0; k = 0
    while t < t1 - 0.05:
        bar = int(k / 8) % 4; ch = chords[bar]
        sub = k % 8
        if sub in (0, 3, 4, 6):
            for j, m in enumerate(ch):
                put(music, t + j * 0.012, pl(m - 12 + (12 if j > 1 else 0), 0.6), 0.16 * g)
        if sub % 2 == 0:
            mm = melody[(k // 2) % len(melody)]
            if mm: put(music, t, xylo(mm, 0.45), 0.22 * g)
        if sub in (2, 6): put(music, t, clap(), 0.25 * g)
        if sub in (0, 4): put(music, t, kick(), 0.35 * g)
        if sub == 0: put(music, t, lp(saw(midi(ch[0] - 24), beat * 3.5), 400) * env(int(beat * 3.5 * SR), 0.01, 0.2), 0.12 * g)
        t += beat / 2; k += 1
# ---- ep2 cues
# guard march (shared across loop seam): drum hits on every guard hop + low brass stabs
def march(t0, t1, g=1.0):
    k = t0
    while k < t1 - 0.01:
        put(music, k, kick(), 0.55 * g)
        put(music, k + beat / 2, clap(), 0.18 * g)
        k += beat
    for m0 in np.arange(t0, t1 - 0.05, beat * 2):
        put(music, m0, lp(sum(saw(midi(m), 0.25) for m in (43, 50, 55)), 900) * env(int(0.25 * SR), 0.01, 0.1), 0.12 * g)
march(0.0, 1.55)
march(26.75, TOTAL)
# tape-stop PAUSE at 1.55, then near silence (the joke) until 3.0
put(sfx, 1.42, bp(noise(0.03), 1500, 6000) * np.exp(-tt(0.03) * 120), 0.8)  # button click
put(sfx, 1.55, sweep(600, 60, 0.35, 'saw') * env(int(0.35 * SR), 0.003, 0.1), 0.18)
put(sfx, 1.55, lp(noise(0.35), 800) * np.linspace(1, 0, int(0.35 * SR)), 0.4)
put(sfx, 1.9, sine(1900, 0.08) * env(int(0.08 * SR), 0.003, 0.03), 0.25)
# cut whoosh helper
def whoosh(t0, g=0.35):
    put(sfx, t0 - 0.12, bp(noise(0.3), 400, 4000) * np.sin(np.linspace(0, np.pi, int(0.3 * SR))) ** 2, g)
for c in (3.0, 6.4, 9.6, 14.3, 16.5, 18.7, 23.9, 26.75):
    whoosh(c)
# quiet paused hum + boop
put(music, 3.0, lp(sine(midi(48), 3.2) + 0.5 * sine(midi(55), 3.2), 600) * env(int(3.2 * SR), 0.2, 0.3), 0.06)
put(sfx, 3.5, sweep(500, 1400, 0.12) * env(int(0.12 * SR), 0.003, 0.04), 0.45)
for i in range(3): put(sfx, 4.15 + i * 0.55, sine(1100, 0.05) * env(int(0.05 * SR), 0.003, 0.02), 0.2)
put(sfx, 5.9, bp(noise(0.25), 2000, 6000) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 30 * tt(0.25)))), 0.08)
# unpause tape start
put(sfx, 6.15, sweep(60, 600, 0.25, 'saw') * env(int(0.25 * SR), 0.003, 0.05), 0.15)
# royal fanfare + chain jingle + sparkle as the queen descends
fan = [(0.0, 60), (0.12, 64), (0.24, 67), (0.36, 72)]
for dt, m in fan:
    put(music, 6.4 + dt, lp(saw(midi(m), 0.5) + saw(midi(m) * 1.005, 0.5), 2200) * env(int(0.5 * SR), 0.01, 0.2), 0.12)
put(music, 6.88, lp(sum(saw(midi(m), 1.2) for m in (60, 64, 67, 72)), 2500) * env(int(1.2 * SR), 0.01, 0.6), 0.09)
for i in range(14): put(sfx, 6.45 + i * 0.05, sine(2600 + (i % 3) * 400, 0.08) * np.exp(-tt(0.08) * 40), 0.08)
put(sfx, 7.12, kick(), 0.5)
for i in range(12): put(sfx, 7.15 + i * 0.035, sine(1800 + i * 250, 0.3) * np.exp(-tt(0.3) * 10), 0.05)
# light court theme under the conversation
theme(7.6, 14.3, 0.6)
put(sfx, 10.4, sweep(700, 1300, 0.1) * env(int(0.1 * SR), 0.003, 0.03), 0.25)  # bubble pop
put(sfx, 11.5, sweep(700, 1300, 0.1)[::-1] * env(int(0.1 * SR), 0.003, 0.03), 0.2)
for f in (3520, 4186): put(sfx, 12.25, sine(f, 0.6) * np.exp(-tt(0.6) * 6), 0.12)  # gleam ting
put(sfx, 13.75, kick(), 0.3)
# dramatic price sting + drone
put(music, 14.3, lp(sum(saw(midi(m), 2.2) for m in (36, 43, 48)), 600) * env(int(2.2 * SR), 0.01, 1.0), 0.16)
put(music, 14.3, lp(saw(midi(24), 4.4) + saw(midi(24) * 1.006, 4.4), 250) * env(int(4.4 * SR), 0.3, 0.8), 0.12)
for f in (3520, 4186): put(sfx, 15.5, sine(f, 0.6) * np.exp(-tt(0.6) * 6), 0.12)
for i in range(3): put(sfx, 16.7 + i * 0.25, sweep(500, 900, 0.08) * env(int(0.08 * SR), 0.003, 0.03), 0.18)  # ? pops
# quirky deadpan + mystery
pz = [64, 67, 64, 60, 62, 65, 62, 59]
for i, m in enumerate(pz): put(music, 18.7 + i * 0.27, pl(m, 0.25) * np.exp(-tt(0.25) * 14), 0.28)
for i, m in enumerate([76, 79, 83, 88, 83, 79, 76, 83]):
    put(music, 21.1 + i * 0.22, sine(midi(m), 0.7) * np.exp(-tt(0.7) * 5) * env(int(0.7 * SR), 0.002), 0.11)
put(sfx, 21.35, kick(), 0.35)
put(music, 21.1, lp(saw(midi(40), 2.8) + saw(midi(40) * 1.006, 2.8), 500) * env(int(2.8 * SR), 0.4, 0.6), 0.08)
put(sfx, 22.85, sweep(300, 120, 0.25, 'saw') * np.exp(-tt(0.25) * 8), 0.2)  # tug twang
put(sfx, 22.85, kick(), 0.4)
# tick tock + GUARDS hit
for i in range(4): put(sfx, 24.0 + i * 0.42, bp(noise(0.03), 2500 if i % 2 == 0 else 1600, 7000) * np.exp(-tt(0.03) * 150), 0.5)
put(music, 24.0, lp(saw(midi(31), 1.8), 400) * env(int(1.8 * SR), 0.1, 0.5), 0.1)
put(music, 25.85, lp(sum(saw(midi(m), 0.9) for m in (31, 38, 43, 50)), 1200) * env(int(0.9 * SR), 0.01, 0.5), 0.2)
put(sfx, 25.85, kick(), 0.8)
poof = lp(noise(0.35), 900) * np.exp(-tt(0.35) * 10)
for i in range(4): put(sfx, 25.9 + i * 0.07, poof, 0.6)

# ------------------------------------------------ VOICES
for k, t0 in VO.items():
    x, sr = sf.read(f'vo/{k}.wav')
    if x.ndim > 1: x = x.mean(1)
    x = x[:max(0, int((TOTAL - t0) * SR))]
    g = 1.0
    put(vox, t0, x, g)

# ducking: music down under voice
venv = np.abs(vox); venv = lp(venv, 4) * 6; venv = np.clip(venv, 0, 1)
duck = 1 - 0.55 * venv
music_d = music * duck
mix = music_d * 0.9 + sfx * 0.8 + vox * 1.0
# the pause gag: music + sfx drop out right after the tape-stop
a, b = int(1.9 * SR), int(3.0 * SR)
mix[a:b] = vox[a:b] + sfx[a:b] * 0.8
mix = np.tanh(mix * 1.1) * 0.95
sf.write('mix.wav', np.stack([mix, mix], 1).astype(np.float32), SR)
print('peak', float(np.abs(mix).max()), 'rms', float(np.sqrt((mix ** 2).mean())))
