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
theme(3.6, 28.4)
# tension: low drone + brass hit
put(music, 28.4, lp(saw(midi(31), 5.0) + saw(midi(31) * 1.005, 5.0), 300) * env(int(5 * SR), 0.8, 1.0), 0.12)
brass = lp(sum(saw(midi(m), 1.6) for m in (31, 38, 43)), 700) * env(int(1.6 * SR), 0.05, 0.8)
put(music, 30.6, brass, 0.22)
put(music, 31.0, lp(saw(midi(29), 1.4), 500) * env(int(1.4 * SR), 0.1, 0.6), 0.12)
# pizzicato sneak 35.4-38.0
pz = [64, 67, 64, 60, 62, 65, 62, 59, 60, 64, 67, 72]
for i, m in enumerate(pz):
    put(music, 35.4 + i * 0.22, pl(m, 0.25) * np.exp(-tt(0.25) * 14), 0.3)
# hero swell 38.0-41.4 + drum roll
for m in (60, 64, 67, 72):
    d = 3.4; x = lp(saw(midi(m), d) + saw(midi(m) * 1.004, d), 1200) * np.linspace(0.05, 1, int(d * SR)) * env(int(d * SR), 0.05, 0.15)
    put(music, 38.0, x, 0.06)
roll_t = 38.6
while roll_t < 41.3:
    put(music, roll_t, bp(noise(0.06), 200, 4000) * np.exp(-tt(0.06) * 50), 0.12 + 0.25 * (roll_t - 38.6) / 2.7)
    roll_t += 0.045
put(music, 41.0, kick(), 0.6)
# twist sting at 41.55 then sad music box 43.4-45.6
st = sum(lp(saw(midi(m), 1.8), 1500) for m in (61, 65, 68, 72)) * np.exp(-tt(1.8) * 2.2) * env(int(1.8 * SR), 0.005)
put(music, 41.6, st, 0.12)
box = [69, 72, 76, 74, 72, 69, 71, 72]
for i, m in enumerate(box):
    put(music, 43.4 + i * 0.27, sine(midi(m + 12), 0.8) * np.exp(-tt(0.8) * 6) * env(int(0.8 * SR), 0.002), 0.14)

# ------------------------------------------------ SFX
# dryer rumble shared across loop seam: R covers 46.6..48.0 then 0..2.2
R_len = (TOTAL - 46.6) + 2.2
R = lp(noise(R_len), 140, 3) * 2.2
tR = tt(R_len)
R *= (0.75 + 0.25 * np.sin(2 * np.pi * 2.2 * tR))
thumps = np.zeros_like(R)
for k in np.arange(0, R_len, 0.42): put(thumps, k, kick() * 0.5)
R += thumps * 0.6
cut = int((TOTAL - 46.6) * SR)
ramp = np.ones(cut); ramp[:int(0.4 * SR)] = np.linspace(0.2, 1, int(0.4 * SR))
put(sfx, 46.6, R[:cut] * ramp, 0.5)
put(sfx, 0.0, R[cut:] * env(len(R) - cut, 0.0, 0.25), 0.5)
# crack zap, whoosh, suction pop
put(sfx, 0.85, bp(noise(0.5), 2000, 7000) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 37 * tt(0.5)))) * env(int(0.5 * SR), 0.01, 0.2), 0.25)
put(sfx, 1.35, bp(noise(0.45), 300, 3000) * np.linspace(0, 1, int(0.45 * SR)) ** 2, 0.5)
put(sfx, 1.8, sweep(300, 1400, 0.08) * env(int(0.08 * SR), 0.002, 0.03), 0.6)
# falling whistle and poof
put(sfx, 2.25, sweep(1800, 500, 1.3) * env(int(1.3 * SR), 0.05, 0.1), 0.18)
put(sfx, 2.25, bp(noise(1.3), 200, 1200) * 0.4 * env(int(1.3 * SR), 0.1, 0.2), 0.3)
poof = lp(noise(0.35), 900) * np.exp(-tt(0.35) * 10)
put(sfx, 3.6, poof, 1.4)
# remy pop + power on beep-boop
put(sfx, 7.0, poof, 0.9)
put(sfx, 7.35, sine(1320, 0.07) * env(int(0.07 * SR), 0.003, 0.02), 0.3); put(sfx, 7.45, sine(1760, 0.09) * env(int(0.09 * SR), 0.003, 0.03), 0.3)
def beep(t0, f=1500): put(sfx, t0, sine(f, 0.06) * env(int(0.06 * SR), 0.003, 0.02), 0.25)
beep(10.62); beep(11.9)
# button click + sting with screams
put(sfx, 13.2, bp(noise(0.03), 1500, 6000) * np.exp(-tt(0.03) * 120), 0.8)
put(sfx, 13.3, lp(sum(saw(midi(m), 0.6) for m in (72, 75, 78)), 2500) * np.exp(-tt(0.6) * 5), 0.08)
# timer slam + ticks
put(sfx, 16.2, kick(), 0.6); put(sfx, 16.2, bp(noise(0.1), 1000, 5000) * np.exp(-tt(0.1) * 40), 0.4)
tick = bp(noise(0.02), 3000, 8000) * np.exp(-tt(0.02) * 200)
k = 17.2
while k < 41.2:
    if not (34.3 < k < 35.5): put(sfx, k, tick, 0.35 if k < 36 else 0.5)
    k += 1.0
# race: slide whistle, coins, creak, twang, splat
put(sfx, 22.4, sweep(600, 1500, 0.6) * env(int(0.6 * SR), 0.02, 0.1), 0.15)
put(sfx, 22.4, bp(noise(2.0), 400, 2500) * env(int(2.0 * SR), 0.1, 0.3), 0.18)
coin = lambda: sum(np.sin(2 * np.pi * f * tt(0.35)) * np.exp(-tt(0.35) * 12) for f in (2637, 3520, 4186)) / 3
for c in (24.55, 25.05, 25.55, 26.05):
    put(sfx, c, coin(), 0.35); put(sfx, c + 0.06, coin(), 0.2)
put(sfx, 26.4, bp(noise(0.5), 300, 900) * (0.5 + 0.5 * np.sin(2 * np.pi * 30 * tt(0.5))), 0.12)
tw = sweep(220, 110, 0.5, 'saw') * np.exp(-tt(0.5) * 6) * (1 + 0.5 * np.sin(2 * np.pi * 18 * tt(0.5)))
put(sfx, 26.95, lp(tw, 2000), 0.35)
put(sfx, 27.2, lp(noise(0.3), 1500) * np.exp(-tt(0.3) * 14) + kick() [:int(0.3 * SR)] * 0.6, 0.8)
# beast rumble + growl
rum = lp(noise(3.0), 90, 3) * 3.0 * env(int(3 * SR), 0.2, 1.0)
put(sfx, 28.4, rum, 0.7)
put(sfx, 31.0, lp(noise(1.3) * (0.6 + 0.4 * np.sin(2 * np.pi * 23 * tt(1.3))), 400) * env(int(1.3 * SR), 0.1, 0.4), 0.25)
# mute beep (silence after)
put(sfx, 34.3, sine(1900, 0.09) * env(int(0.09 * SR), 0.003, 0.03), 0.4)
# leap whoosh, shimmer
put(sfx, 41.0, bp(noise(0.5), 400, 4000) * np.linspace(0.2, 1, int(0.5 * SR)) * env(int(0.5 * SR), 0.01, 0.1), 0.45)
for i in range(10): put(sfx, 41.25 + i * 0.03, sine(2000 + i * 300, 0.25) * np.exp(-tt(0.25) * 12), 0.05)
# record scratch
sc = bp(noise(0.45), 300, 3000) * np.abs(np.sin(2 * np.pi * np.cumsum(np.linspace(9, 2, int(0.45 * SR))) / SR))
put(sfx, 41.5, sc * env(int(0.45 * SR), 0.005, 0.1), 0.7)
# landing thud, door slam, start button
put(sfx, 45.72, kick() * 0.8 + lp(noise(0.3), 600)[:int(0.3 * SR)] * np.exp(-tt(0.3) * 15), 0.8)
put(sfx, 45.96, (kick() * 1.0 + lp(noise(0.3), 2500) * np.exp(-tt(0.3) * 20)), 1.0)
put(sfx, 46.5, sine(1200, 0.12) * env(int(0.12 * SR), 0.003, 0.04), 0.35)

# ------------------------------------------------ VOICES
for k, t0 in VO.items():
    x, sr = sf.read(f'vo/{k}.wav')
    if x.ndim > 1: x = x.mean(1)
    if k == 'v16':  # cut off "Not the—" abruptly at loop point
        x = x[:int((48.0 - t0) * SR)]
    g = 1.0
    if k in ('v04', 'v05'): g = 0.8
    put(vox, t0, x, g)

# ducking: music down under voice
venv = np.abs(vox); venv = lp(venv, 4) * 6; venv = np.clip(venv, 0, 1)
duck = 1 - 0.55 * venv
music_d = music * duck
mix = music_d * 0.9 + sfx * 0.8 + vox * 1.0
# the mute gag: total silence 34.4-35.4
a, b = int(34.42 * SR), int(35.4 * SR)
mix[a:b] = 0
fade = int(0.02 * SR); mix[a - fade:a] *= np.linspace(1, 0, fade)
mix = np.tanh(mix * 1.1) * 0.95
sf.write('mix.wav', np.stack([mix, mix], 1).astype(np.float32), SR)
print('peak', float(np.abs(mix).max()), 'rms', float(np.sqrt((mix ** 2).mean())))
