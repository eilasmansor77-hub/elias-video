"""Synthesizes the 30s soundtrack (120 BPM warm pad + kick + scene-synced whooshes/hits). Needs numpy."""
import numpy as np, wave, sys
SR = 44100; DUR = 30.0; N = int(SR * DUR)
t = np.arange(N) / SR
out = np.zeros((N, 2))
rs = np.random.default_rng(3)

def env(n, a, r):
    e = np.ones(n); ai = int(a * SR); ri = int(r * SR)
    if ai: e[:ai] = np.linspace(0, 1, ai)
    if ri: e[-ri:] *= np.linspace(1, 0, ri)
    return e
def add(sig, at, gain=1.0, pan=0.0):
    i = int(at * SR); sig = sig[:max(0, N - i)]
    out[i:i + len(sig), 0] += sig * gain * (1 - pan) ; out[i:i + len(sig), 1] += sig * gain * (1 + pan)
def lowpass(x, a):  # one-pole
    y = np.empty_like(x); acc = 0.0
    for i in range(len(x)): acc += a * (x[i] - acc); y[i] = acc
    return y

def kick():
    d = .45; tt = np.arange(int(d * SR)) / SR
    f = 45 + 110 * np.exp(-tt * 30); ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-tt * 7)
def hat():
    d = .08; n = rs.standard_normal(int(d * SR)); n = n - lowpass(n, .3)
    return n * np.exp(-np.arange(len(n)) / SR * 60)
def whoosh(d=.9):
    n = rs.standard_normal(int(d * SR)); k = np.linspace(0, 1, len(n))
    y = np.empty_like(n); acc = 0
    a = .01 + .25 * k ** 2
    for i in range(len(n)): acc += a[i] * (n[i] - acc); y[i] = acc
    return y * (k ** 2) * 2.2
def impact():
    d = 1.6; tt = np.arange(int(d * SR)) / SR
    boom = np.sin(2 * np.pi * (38 + 40 * np.exp(-tt * 8)) * tt) * np.exp(-tt * 3)
    n = rs.standard_normal(len(tt)); n = lowpass(n, .08) * np.exp(-tt * 5) * 3
    return boom + n
def chime(f):
    d = 1.2; tt = np.arange(int(d * SR)) / SR
    return (np.sin(2 * np.pi * f * tt) + .4 * np.sin(2 * np.pi * f * 2.01 * tt)) * np.exp(-tt * 4)
def pad(freqs, d):
    tt = np.arange(int(d * SR)) / SR; s = np.zeros(len(tt))
    for f in freqs:
        for det in (-.7, 0, .7):
            s += np.sign(np.sin(2 * np.pi * (f + det) * tt + rs.random() * 6)) * .25 + np.sin(2 * np.pi * (f + det) * tt)
    s = lowpass(s / len(freqs), .03)
    return s * env(len(tt), .3, .4)

beat = .5
# chord progression (Am7 - Fmaj7 - Cmaj7 - G), 2 bars each = 4s
chords = [[110, 130.8, 164.8, 196], [87.3, 110, 130.8, 164.8], [130.8, 164.8, 196, 246.9], [98, 123.5, 146.8, 196]]
for i, st in enumerate(np.arange(0, 30, 4)):
    add(pad(chords[i % 4], 4.2), st, .16)
# hook: hits on each word slam, sparse
for at in (0.35, 0.85, 1.35): add(kick(), at, .9)
add(impact(), 1.85, .55)
# groove from 3s on (drops out briefly for brand reveal at 7s)
for b in np.arange(3, 29.5, beat):
    if 6.5 <= b < 7.5 or b >= 28: continue
    add(kick(), b, .75 if (b / beat) % 2 == 0 else .55)
    add(hat(), b + beat / 2, .25, pan=.3)
    if b >= 11.5: add(hat(), b + beat / 4 * 3, .12, pan=-.3)
# transitions
for at in (2.2, 6.2, 10.7, 19.3, 23.8): add(whoosh(), at, .35)
for at in (7.0, 20.0, 24.5, 28.1): add(impact(), at, .6)
for at, f in ((8.4, 880), (12.0, 660), (14.6, 740), (17.3, 880), (21.3, 988), (27.1, 1318)): add(chime(f), at, .18)
# simple stereo widen + soft clip + fades
out = np.tanh(out * 1.1)
fade = np.ones(N); fade[:int(.05 * SR)] = np.linspace(0, 1, int(.05 * SR)); fade[-int(1.5 * SR):] = np.linspace(1, 0, int(1.5 * SR))
out *= fade[:, None] * .85
pcm = (np.clip(out, -1, 1) * 32767).astype('<i2')
with wave.open(sys.argv[1] if len(sys.argv) > 1 else 'out/music.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
