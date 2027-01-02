"""The sounds of the capture -> game/snd: cri1, cri2 (the attack), coeur (one heart beat in the silence), apres (ears that ring, and something dragged away)
A scream frightens because it is rough: the voice beats 40 to 110 times a second (Arnal and others, 2015). Here Mamie's own cries are laid on each other at four heights, made rough that way, and a blow in the low notes falls on the first instant.
python3 tools/cri.py, then python3 tools/pack.py"""
from paths import ROOT
import subprocess, numpy as np
from scipy.signal import butter, sosfilt, resample_poly, fftconvolve
SR = 44100; O = ROOT + 'game/snd/'; rng = np.random.default_rng(66); bp = lambda x, a, b, n=2: sosfilt(butter(n, [a, b], 'band', fs=SR, output='sos'), x); lp = lambda x, a: sosfilt(butter(2, a, 'low', fs=SR, output='sos'), x); hp = lambda x, a: sosfilt(butter(2, a, 'high', fs=SR, output='sos'), x)
def read(k): return np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', O + k + '.mp3', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout, '<f4').astype('f8')
def out(k, x, br=96, norm=.95): x = x / np.abs(x).max() * norm; subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', '-b:a', f'{br}k', O + k + '.mp3'], input=(x * 32767).astype('<i2').tobytes(), check=True); print(k, round(len(x) / SR, 2), 's', round(20 * np.log10(np.sqrt((x[:int(.8 * SR)] ** 2).mean())), 1), 'dB in the first .8 s')
def bend(x, curve):   # plays x at a speed that changes: curve(u) for u from 0 to 1
    n = len(x); pos = [0.]; 
    sp = curve(np.linspace(0, 1, 4 * n)); p = np.cumsum(sp); p = p[p < n - 2]; i = p.astype(int); w = p - i; return x[i] * (1 - w) + x[i + 1] * w
def fit(x, n): return np.r_[x, np.zeros(max(0, n - len(x)))][:n]
rms = lambda x: np.sqrt((x ** 2).mean()) + 1e-9
def cri(k, seed, hi):
    n = int(1.9 * SR); t = np.arange(n) / SR; r = np.random.default_rng(seed); V = read('v_shriek'); V = V[np.argmax(np.abs(V) > .05):]; C = read('scream'); C = C[np.argmax(np.abs(C) > .05):]; y = np.zeros(n)
    for a, sp, g, at in ((V, 1.0 * hi, 1., 0), (V, .62 * hi, .9, .012), (V, 1.48 * hi, .7, .02), (C, .8, .8, 0), (C, .5, .6, .03), (V, .40, .55, .05)):
        x = bend(a, lambda u, sp=sp: sp * (1 + .10 * np.sin(2 * np.pi * 7 * u + seed) * u + .16 * np.exp(-u * 30) - .22 * u)); x = fit(np.r_[np.zeros(int(at * SR)), x], n); y += g * x / rms(x[:SR])
    f = 62 + 34 * np.sin(2 * np.pi * 1.7 * t + seed) + 10 * lp(r.standard_normal(n), 6) / rms(lp(r.standard_normal(n), 6)); rough = .5 - .5 * np.cos(2 * np.pi * np.cumsum(f) / SR); y = y * (.28 + .95 * rough ** 1.4); y = np.tanh(y / rms(y) * .9); y = .9 * y + .55 * bp(y, 2200, 4800)
    # strings that grate, all half a tone apart, sliding up
    s = sum(np.sign(np.sin(2 * np.pi * np.cumsum(m * (1 + .45 * np.clip(t / .25, 0, 1) ** .5 + .012 * np.sin(2 * np.pi * 8.3 * t + m))) / SR)) for m in (740, 784, 830, 1109, 1175, 1568, 1661)); s = bp(s, 900, 7000); y += .34 * s / rms(s) * np.exp(-t / .8)
    env = np.interp(t, [0, .004, 1.15, 1.55, 1.9], [0, 1, .82, .25, 0]); y = hp(y * env, 160)
    bang = np.sin(2 * np.pi * np.cumsum(38 + 90 * np.exp(-t / .05)) / SR) * np.exp(-t / .42) * 3.4 + lp(r.standard_normal(n), 420) * np.exp(-t / .07) * 9 + hp(r.standard_normal(n), 2500) * np.exp(-t / .018) * 2.2 + bp(np.tanh(6 * np.sin(2 * np.pi * np.cumsum(55 + 60 * np.exp(-t / .07)) / SR)), 110, 700) * np.exp(-t / .30) * 1.6        # the last one is for a phone, that cannot play very low notes
    z = np.tanh((y + bang) * .62); ir = lp(r.standard_normal(int(.9 * SR)) * np.exp(-np.arange(int(.9 * SR)) / SR * 7), 5200); ir /= np.sqrt((ir ** 2).sum()); z = z + .22 * fftconvolve(z, ir)[:n]; out(k, np.tanh(z * 1.1) * np.interp(t, [0, 1.6, 1.9], [1, 1, 0]))
def coeur():
    n = int(.62 * SR); t = np.arange(n) / SR; x = sum(g * np.where(t > a, np.sin(2 * np.pi * np.cumsum(46 + 50 * np.exp(-np.clip(t - a, 0, 9) / .03)) / SR) * np.exp(-np.clip(t - a, 0, 9) / .07), 0) for a, g in ((.0, 1), (.19, .75))); x = np.tanh(2.6 * x) + .5 * bp(np.tanh(5 * x), 90, 420); out('coeur', x * np.interp(t, [0, .003, .55, .62], [0, 1, 1, 0]), 64, .9)
def apres():
    n = int(2.9 * SR); t = np.arange(n) / SR; ring = (np.sin(2 * np.pi * 3620 * t) + .6 * np.sin(2 * np.pi * 3651 * t) + .25 * np.sin(2 * np.pi * 5230 * t)) * np.interp(t, [0, .05, .5, 2.9], [0, .16, .12, 0]); thud = np.where(t > .02, np.sin(2 * np.pi * np.cumsum(44 + 70 * np.exp(-t / .04)) / SR) * np.exp(-t / .22), 0) * 1.0 + lp(rng.standard_normal(n), 300) * np.exp(-t / .06) * 2
    drag = np.zeros(n)
    for a, d in ((.85, .55), (1.65, .6), (2.3, .45)): e = np.where((t > a) & (t < a + d), np.sin(np.pi * np.clip((t - a) / d, 0, 1)) ** 1.4, 0); drag += e * (bp(rng.standard_normal(n), 180, 900) * .55 + bp(rng.standard_normal(n), 1200, 3000) * .12 * (1 + np.sin(2 * np.pi * 27 * t)))   # cloth pulled along the floor, by jerks
    out('apres', ring + thud + drag, 72, .8)
if __name__ == '__main__': cri('cri1', 3, 1.); cri('cri2', 8, 1.16); coeur(); apres()
