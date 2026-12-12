import json, sys, wave
import numpy as np
SR = 48000
rng = np.random.default_rng(7)
def bandnoise(n, lo, hi):
    spec = np.fft.rfft(rng.standard_normal(n)); f = np.fft.rfftfreq(n, 1/SR)
    spec[(f < lo) | (f > hi)] = 0; x = np.fft.irfft(spec, n); return x / (np.abs(x).max() + 1e-9)
def strokes_env(n, seg=(0.07, 0.22), gap=(0.015, 0.06), smooth=0.012):
    env = np.zeros(n); i = 0
    while i < n:
        L = int(rng.uniform(*seg) * SR); a = int(smooth * SR)
        e = np.ones(L) * rng.uniform(0.55, 1.0); e[:a] *= np.linspace(0, 1, a); e[-a:] *= np.linspace(1, 0, a)
        env[i:i+L] = e[:max(0, min(L, n-i))]; i += L + int(rng.uniform(*gap) * SR)
    return env
def marker(d):   n = int(d*SR); return bandnoise(n, 1800, 7000) * strokes_env(n) * 0.06
def colour(d):
    n = int(d*SR); env = strokes_env(n, (0.15, 0.4), (0.01, 0.03), 0.04)
    return bandnoise(n, 500, 3500) * env * 0.035
def bell(f0=392, d=3.5, amp=0.32):
    t = np.arange(int(d*SR))/SR; x = np.zeros_like(t)
    for r, a, dec in [(0.5,.5,1.2),(1,1,1.6),(1.19,.6,2.2),(1.5,.45,2.6),(2,.5,3),(2.5,.3,4),(3,.25,5),(4.07,.2,6.5)]:
        x += a*np.sin(2*np.pi*f0*r*t)*np.exp(-dec*t)
    x *= np.minimum(1, t/0.004); return x/np.abs(x).max()*amp
def sparkle(amp=0.12):
    out = np.zeros(int(1.4*SR))
    for k, f in enumerate([1568, 1976, 2349, 3136, 2637]):
        t = np.arange(int(0.8*SR))/SR; s = np.sin(2*np.pi*f*t)*np.exp(-6*t)*np.minimum(1, t/0.003)
        o = int(k*0.07*SR); out[o:o+len(s)] += s
    return out/np.abs(out).max()*amp
def whoosh(d=0.7, amp=0.22):
    n = int(d*SR); x = rng.standard_normal(n); y = np.zeros(n); s = 0.0
    cut = np.concatenate([np.linspace(300, 4000, n//2), np.linspace(4000, 500, n-n//2)])
    for i in range(n):
        a = 1-np.exp(-2*np.pi*cut[i]/SR); s += a*(x[i]-s); y[i] = s
    env = np.sin(np.linspace(0, np.pi, n))**2; y *= env; return y/np.abs(y).max()*amp
def pop(amp=0.25):
    t = np.arange(int(0.12*SR))/SR; f = 520*np.exp(-t*14)+140
    return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*30)*amp
spec = json.load(open(sys.argv[1])); total = spec["totalSec"]
mix = np.zeros(int(total*SR)+SR)
def put(at, x):
    o = int(at*SR); mix[o:o+len(x)] += x[:len(mix)-o]
for ev in spec["events"]:
    k, at = ev["type"], ev["at"]
    if k == "draw":   # hand drawing an element: 2/3 ink then 1/3 colour
        d = ev["dur"]; put(at, marker(d*2/3)*ev.get("vol",1)); put(at+d*2/3, colour(d/3)*ev.get("vol",1))
    else: put(at, {"bell":bell,"sparkle":sparkle,"whoosh":whoosh,"pop":pop}[k]()*ev.get("vol",1))
mix = mix[:int(total*SR)]; mix = np.clip(mix, -1, 1)
w = wave.open(sys.argv[2], "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((mix*32767).astype(np.int16).tobytes()); w.close()
