"""Mamie hums our tune (theme.py), mouth closed -> game/snd/hum1.mp3 (bars 1-4), hum2 (5-8), hum3 (9-16, unfinished), humg (13-16, slowly, when she keeps you) and humz (the missing last note, heard there and nowhere else)
Her own voice: the sound of the "m" and of the open vowel are taken from recordings of hers already in the game (v_s3, v_m3, v_s1), then WORLD sings them on the notes.
usage: python3 tools/fredon.py   (pip install pyworld scipy), then python3 tools/pack.py"""
from paths import ROOT, WORK
from theme import A1, A2, B, A3
import subprocess, os, numpy as np, pyworld as pw
from scipy.signal import butter, sosfilt
SR = 24000; FP = 5.; rng = np.random.default_rng(8); SND = ROOT + 'game/snd/'; sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
N = {n: i for i, n in enumerate(['C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'G#', 'A', 'Bb', 'B'])}; hz = lambda s: 440 * 2 ** ((N[s[:-1]] + 12 * (int(s[-1]) + 1) - 69 - 12) / 12)   # an octave below the music box
flt = lambda x, f, kind, n=2: sosfilt(butter(n, f, kind, fs=SR, output='sos'), x)
def read(k): return np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', SND + k + '.mp3', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout, '<f4').astype('f8')
def slow(n, sec): k = max(2, int(sec * 1000 / FP)); w = np.hanning(k * 2 + 1); return np.convolve(rng.standard_normal(n + 4 * k), w / np.sqrt((w ** 2).sum()), 'same')[2 * k:2 * k + n]
def mouths():
    """closed (m) and open (a) frames of her voice, each with the same loudness"""
    M, O = [], []; F = None
    for k in ('v_s3', 'v_m3', 'v_s1', 'v_h4'):
        x = read(k); f, t = pw.harvest(x, SR, f0_floor=75, f0_ceil=520, frame_period=FP); sp = pw.cheaptrick(x, f, t, SR); F = np.linspace(0, SR / 2, sp.shape[1]); e = sp[:, (F > 100) & (F < 5000)].mean(1); q = 10 * np.log10(sp[:, (F > 900) & (F < 4000)].mean(1) / sp[:, (F > 100) & (F < 500)].mean(1)); loud = 10 * np.log10(e / e.max()) > -7; v = f > 0
        for i in np.flatnonzero(v & loud): (M if -33 < q[i] < -25 else O if -13 < q[i] < -6 else []).append(sp[i] / e[i])
    print(len(M), 'closed frames', len(O), 'open frames'); w = lambda A: np.array([np.exp(np.log(np.array(A)[max(0, i - 2):i + 3]).mean(0)) for i in range(len(A))]); return w(M), w(O), F
def sing(notes, beat, M, O, F, last=1.0):
    """notes: (bar, beat, length, name). One continuous voice that leans from note to note"""
    b0 = notes[0][0]; end = max(3 * (b - b0) + c + d for b, c, d, _ in notes) * beat + .5; n = int((end + .3) * 1000 / FP); t = np.arange(n) * FP / 1000; lp = np.zeros(n); amp = np.zeros(n); op = np.zeros(n); k0 = 0; at0 = .22
    st = [at0 + (3 * (b - b0) + c) * beat + rng.normal(0, .025) + (.10 * beat if c == 2 else 0) for b, c, d, _ in notes]
    for i, (b, c, d, p) in enumerate(notes):
        a = st[i]; z = st[i + 1] if i + 1 < len(notes) else a + d * beat * last; f = np.log2(hz(p)) + rng.normal(-.008, .010); pf = np.log2(hz(notes[i - 1][3])) if i else f - .10; hold = (t >= a - .05); g = sm(a - .05, a + .11 + .05 * abs(f - pf) * 12 / 7, t); lp = np.where(hold, pf + (f - pf) * g, lp)
        rest = d * beat > 1.5 * beat and (b % 4 == 3); e1 = z - (.30 if rest else .02); q = sm(a - .03, a + .09, t) * (1 - sm(e1 - .16, e1 + (.12 if rest else .03), t)); loud = (1.0 if c == 0 else .80) * (.86 + .14 * (d > 1)); shape = np.interp(t, [a, a + .15, z], [.75, 1, .66]); amp = np.maximum(amp, q * loud * shape * np.where((t > a - .03) & (t < z + .2), 1, 0)); op = np.maximum(op, np.sin(np.pi * np.clip((t - a) / max(.2, z - a), 0, 1)) ** 1.5 * (.52 if c == 0 else .34) * ((t > a) & (t < z)))
    amp = np.maximum(amp, .0); vib = .0115 * (1 + .4 * slow(n, .5)) * np.sin(2 * np.pi * np.cumsum(5.0 + .5 * slow(n, .4)) * FP / 1000) * 1.9; f = 2 ** lp * (1 + vib + .007 * slow(n, .35) + .0035 * rng.standard_normal(n))
    for c in rng.choice(np.flatnonzero(amp > .5), 1): f[c:c + 9] *= 1.10                                       # the voice breaks a little, once
    im = np.clip(np.round(len(M) / 2 + np.cumsum(rng.choice([-1, 0, 1], n))) % (2 * len(M) - 2), 0, None).astype(int); im = np.where(im >= len(M), 2 * len(M) - 2 - im, im); io = np.clip(np.round(len(O) / 2 + np.cumsum(rng.choice([-1, 0, 1], n))) % (2 * len(O) - 2), 0, None).astype(int); io = np.where(io >= len(O), 2 * len(O) - 2 - io, io)
    k = np.hanning(15); k /= k.sum(); mix = lambda A, i: np.apply_along_axis(lambda v: np.convolve(np.r_[np.full(7, v[0]), v, np.full(7, v[-1])], k, 'valid'), 0, np.log(A[i])); E = mix(M, im) * (1 - op)[:, None] + mix(O, io) * op[:, None]
    nose = 2.6 * np.exp(-((np.log2(F + 1) - np.log2(1050)) / .30) ** 2) + 2.0 * np.exp(-((np.log2(F + 1) - np.log2(2300)) / .30) ** 2) - 3.0 * (1 - sm(110, 260, F)); sp = np.exp(E) * 10 ** (nose / 10) * ((amp * np.clip(1 + .07 * slow(n, .05) + .08 * np.sin(2 * np.pi * 5.0 * t + 1), .5, 1.5)) ** 2)[:, None] + 1e-13
    br = np.clip(.26 * (1 + .35 * slow(n, .15)), 0, .8)[:, None] * (.06 + .94 * sm(500, 4000, F)); c = lambda a: np.ascontiguousarray(a, 'f8'); y = pw.synthesize(c(np.where(amp > .004, f, 0.)), c(sp), c(np.clip(br, 1e-3, 1)), SR, FP)
    k = int(.34 * SR); a = np.arange(k) / k; x = flt(rng.standard_normal(k), [700, 3600], 'band'); y = y / np.abs(y).max(); y[:k] += x / np.abs(x).max() * np.sin(np.pi * a) ** 1.4 * (.4 + .6 * a) * .035; return y, np.where(amp > .3, f, 0)          # she takes her breath through the nose first
def write(k, y):
    y = y / np.abs(y).max() * .9; p = subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', 'highpass=f=120,acompressor=threshold=-20dB:ratio=2.2:attack=8:release=140,loudnorm=I=-18:TP=-2', '-ar', '24000', '-b:a', '56k', SND + k + '.mp3'], input=y.astype('<f4').tobytes(), check=True); print(f'{k} {len(y) / SR:.1f} s, {os.path.getsize(SND + k + ".mp3") // 1000} kB')
if __name__ == '__main__':
    M, O, F = mouths()
    for k, notes, beat in (('hum1', A1, .62), ('hum2', A2, .64), ('hum3', B + A3, .66), ('humg', A3, .80), ('humz', [(0, 0, 3.4, 'A4')], .9)):
        y, f = sing(notes, beat, M, O, F); write(k, y); g, t = pw.harvest(read(k), SR, f0_floor=120, f0_ceil=520, frame_period=FP); m = min(len(f), len(g)); ok = (f[:m] > 0) & (g[:m] > 0); d = np.abs(1200 * np.log2(g[:m][ok] / f[:m][ok])); print(f'   in tune: {np.median(d):.0f} cents from what was asked, {100 * (d < 60).mean():.0f} % of the time')
