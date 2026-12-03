"""Sound design for the 6s logo reveal (numpy only)."""
import numpy as np, wave, sys
SR = 44100; N = SR * 6; t = np.arange(N) / SR; out = np.zeros((N, 2)); rs = np.random.default_rng(9)
def lp(x, a):
    y = np.empty_like(x); acc = 0.0
    for i in range(len(x)): acc += a * (x[i] - acc); y[i] = acc
    return y
def add(sig, at, g=1.0, pan=0.0):
    i = int(at * SR); sig = sig[:max(0, N - i)]
    out[i:i+len(sig), 0] += sig * g * (1 - pan); out[i:i+len(sig), 1] += sig * g * (1 + pan)
def tt(d): return np.arange(int(d * SR)) / SR
# rising riser into impact
d = .85; x = rs.standard_normal(int(d * SR)); k = np.linspace(0, 1, len(x))
y = np.empty_like(x); acc = 0
for i in range(len(x)): acc += (.01 + .3 * k[i] ** 3) * (x[i] - acc); y[i] = acc
add(y * k ** 3 * 3, 0, .5)
# drop "plip"
a = tt(.25); add(np.sin(2*np.pi*np.cumsum(900 + 1400*np.exp(-a*25))/SR) * np.exp(-a*18), .82, .35)
# impact boom + sub
a = tt(3.0); boom = np.sin(2*np.pi*np.cumsum(32 + 70*np.exp(-a*6))/SR) * np.exp(-a*1.6)
add(boom, .85, 1.0); add(lp(rs.standard_normal(len(a)), .06) * np.exp(-a*4) * 4, .85, .6)
# warm pad swell (D major add9)
a = tt(5.0); pad = sum(np.sin(2*np.pi*f*a) + .3*np.sin(2*np.pi*f*2.003*a) for f in (73.4, 110, 146.8, 185, 220, 329.6))
env = np.minimum(1, a / 1.2) * np.minimum(1, (5 - a) / 1.0); add(lp(pad, .08) * env * .12, .9, 1)
# reverse whoosh into word rise
x = rs.standard_normal(int(.5*SR)); kk = np.linspace(0,1,len(x)); add(lp(x,.15) * kk**2 * 1.6, .7, .3, -.3)
# bean clicks (wooden)
for i, at in enumerate((2.15, 2.29, 2.43)):
    a = tt(.12); add((np.sin(2*np.pi*(1800+i*250)*a) + .5*rs.standard_normal(len(a))*np.exp(-a*200)) * np.exp(-a*45), at, .35, (i-1)*.4)
# shimmer on light sweep
a = tt(1.4); sh = sum(np.sin(2*np.pi*f*a + i) for i, f in enumerate((2637, 3136, 3951, 4699)))
add(sh * np.sin(np.pi*np.minimum(1, a/1.4)) * np.exp(-a*1.2) * .05, 2.0, 1, .3)
# chime when the sip-curve completes
a = tt(2.5)
for f, g in ((587.3, 1), (880, .6), (1174.7, .4)): add((np.sin(2*np.pi*f*a) + .3*np.sin(2*np.pi*f*3.01*a)) * np.exp(-a*1.8) * .14 * g, 3.55, 1)
out = np.tanh(out * 1.2); f = np.ones(N); f[-int(.5*SR):] = np.linspace(1, 0, int(.5*SR)); out *= f[:, None] * .9
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(out, -1, 1) * 32767).astype('<i2').tobytes())
