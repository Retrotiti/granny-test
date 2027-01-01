"""Mamie's voice -> wav in work/voice/out
1. Kokoro (Apache 2.0, French voice "siwis") speaks the line.  2. WORLD takes the voice apart and ages it: trembling pitch, breath,
lower mouth, cracks, a whisper doubled over the words, a growl under the shouts.  3. --check: a speech recogniser must still understand it.
Needs the folder work/dl/kok (kokoro-multi-lang-v1_0 from the sherpa-onnx releases) and work/dl/wh (whisper base) for --check."""
from paths import ROOT, WORK
import os, sys, wave, subprocess, numpy as np
from scipy.signal import butter, sosfilt
S = WORK + 'voice/'; K = WORK + 'dl/kok/kokoro-multi-lang-v1_0/'; WH = WORK + 'dl/wh/sherpa-onnx-whisper-base/base-'; SR = 24000; FP = 5.; os.makedirs(S + 'out', exist_ok=True)
LINES = dict(c1="Qui est là, dans ma maison ?", c2="J'ai entendu quelque chose.", c3="C'est toi, mon petit ?", c4="Tiens. Un bruit.", c5="Il y a quelqu'un ?",
  s1="Je sais que tu es là.", s2="Sors de là, mon trésor.", s3="Mamie va te trouver.", s4="Tu ne peux pas te cacher longtemps.", s5="Toujours la même cachette.", s6="Viens, mon petit. Viens voir Mamie.", s7="Je sens ton odeur.",
  h1="Te voilà !", h2="Reviens ici !", h3="Je te vois !", h4="Viens voir Mamie !", h5="Ne cours pas dans ma maison !", h6="Je vais t'attraper !", h7="Je te tiens !",
  l1="Où es-tu passé ?", l2="Personne ne sort de ma maison.", l3="Je te retrouverai.", n1="Qui a ouvert cette porte ?", n2="Qui a touché à ma lumière ?", n3="On a touché à mes affaires.",
  m1="Je t'entends respirer.", m2="Parle plus fort, mon petit.", m3="Mamie t'entend, tu sais.", m4="Je connais cette voix.", d1="Tu ne m'auras pas deux fois.", k1="Il est l'heure de dormir.", k2="Bonne nuit, mon petit.", k3="Mamie est très fâchée.",
  z1="Aïe ! Petit monstre.", w1="Qui a pris ma lumière ?", e1="Non ! Ne me laisse pas seule !", i1="Bienvenue chez Mamie.")
#            pitch  range  tremble breath slow  mouth tilt  whisper growl intake
STYLE = dict(calme=(172, 1.25, .030, .30, 1.10, 1.06, 0., .22, 0., 0), cherche=(162, 1.35, .034, .38, 1.16, 1.06, 0., .30, .10, 1), murmure=(148, 1.15, .030, .55, 1.22, 1.08, .5, .55, 0., 1), cri=(262, 1.45, .026, .26, .98, 1.00, 2.2, .18, .42, 0))
style = lambda k: 'cri' if k[0] in 'hze' else 'murmure' if k[0] in 'mwki' else 'cherche' if k[0] in 'sld' else 'calme'
rng = np.random.default_rng(3); sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
flt = lambda x, f, kind, n=2: sosfilt(butter(n, f, kind, fs=SR, output='sos'), x)
def slow_noise(n, sec): k = max(2, int(sec * 1000 / FP)); w = np.hanning(k * 2 + 1); x = np.convolve(rng.standard_normal(n + 4 * k), w / np.sqrt((w ** 2).sum()), 'same')[2 * k:2 * k + n]; return x
class Kokoro:
    def __init__(s):
        import onnxruntime as ort; from piper.phonemize_espeak import EspeakPhonemizer
        s.T = {}; [s.T.__setitem__(*(lambda a: (a[0], int(a[1])))(l.rstrip('\n').rsplit(' ', 1))) for l in open(K + 'tokens.txt', encoding='utf8')]; s.V = np.fromfile(K + 'voices.bin', '<f4').reshape(-1, 510, 1, 256)[30]; s.S = ort.InferenceSession(K + 'model.onnx'); s.E = EspeakPhonemizer()
    def ph(s, t): return ' '.join(''.join(q) for q in s.E.phonemize('fr', t)).replace('-', '')
    def say(s, t, speed=.9, p=None): p = p or s.ph(t); ids = [s.T[c] for c in p if c in s.T]; return s.S.run(None, {'tokens': np.array([[0, *ids, 0]], 'i8'), 'style': s.V[len(ids)], 'speed': np.array([speed], 'f4')})[0].ravel().astype('f8')
def parts(x):
    import pyworld as pw
    f, t = pw.harvest(x, SR, f0_floor=75, f0_ceil=520, frame_period=FP); f = pw.stonemask(x, f, t, SR); return f, pw.cheaptrick(x, f, t, SR), pw.d4c(x, f, t, SR)
def at(a, q): i = np.clip(q.astype(int), 0, len(a) - 1); j = np.minimum(i + 1, len(a) - 1); w = (q - i).reshape(-1, *[1] * (a.ndim - 1)); return a[i] * (1 - w) + a[j] * w
def age(f, sp, ap, st, own=None):
    """f = pitch per frame (0 = no voice), sp = mouth, ap = breath. own = wanted melody in Hz instead of the spoken one"""
    import pyworld as pw
    pitch, rg, trem, br, slow, mouth, tilt, wh, gr, _ = st; n = len(f); rate = np.full(n, slow); on = np.flatnonzero(f > 0)
    if own is None and len(on): rate[max(0, on[-1] - 50):on[-1]] *= 1.22                # old people let the last word drag
    q = np.interp(np.arange(0, np.cumsum(rate)[-1]), np.cumsum(rate), np.arange(n)); v = f[np.clip(np.round(q).astype(int), 0, n - 1)] > 0; fi = np.interp(np.arange(n), on, f[on]) if len(on) else f; g = at(fi, q); sp = np.exp(at(np.log(sp + 1e-16), q)); ap = at(ap, q); m = len(q); t = np.arange(m) * FP / 1000
    mean = np.exp(np.log(g[v]).mean()) if v.any() else 200; h = pitch * (g / mean) ** rg if own is None else own(t)
    h = h * (1 + trem * (1 + .35 * slow_noise(m, .5)) * np.sin(2 * np.pi * np.cumsum(5.1 + .5 * slow_noise(m, .4)) * FP / 1000) + .012 * slow_noise(m, .25) + .0055 * rng.standard_normal(m))
    if own is None and v.sum() > 120:                                                   # the voice cracks once or twice
        for c in rng.choice(np.flatnonzero(v), 1 + (v.sum() > 260)): h[c:c + 11] *= 1.24
    h = np.clip(h, 70, 700); F = np.linspace(0, SR / 2, sp.shape[1]); src = np.clip(F * mouth, 0, SR / 2) / (SR / 2) * (sp.shape[1] - 1); i0 = src.astype(int); i1 = np.minimum(i0 + 1, sp.shape[1] - 1); w = src - i0; sp = np.exp(np.log(sp[:, i0] + 1e-16) * (1 - w) + np.log(sp[:, i1] + 1e-16) * w); ap = ap[:, i0] * (1 - w) + ap[:, i1] * w
    eq = -5 * (1 - sm(120, 330, F)) + 3.2 * np.exp(-((np.log2(F + 1) - np.log2(1150)) / .42) ** 2) + 2.2 * np.exp(-((np.log2(F + 1) - np.log2(3000)) / .35) ** 2) + tilt * np.clip(np.log2((F + 1) / 800), 0, 3); sp = sp * 10 ** (eq / 10)
    b = np.clip(br * (1 + .30 * slow_noise(m, .12)), 0, .9)[:, None] * (.10 + .90 * sm(350, 4200, F)); ap2 = np.clip(1 - (1 - ap) * (1 - b), 1e-4, 1); c = lambda a: np.ascontiguousarray(a, 'f8'); f2 = np.where(v, h, 0.)
    sh = 1 + .11 * slow_noise(m, .03) + .10 * np.sin(2 * np.pi * 5.1 * t + 1); sp = sp * (np.clip(sh, .5, 1.6) ** 2)[:, None]
    y = pw.synthesize(c(f2), c(sp), c(ap2), SR, FP); lev = np.sqrt((y ** 2).mean()) + 1e-9; r = lambda a: a / (np.sqrt((a ** 2).mean()) + 1e-9) * lev
    w_ = flt(pw.synthesize(np.zeros(m), c(sp * 10 ** (1.1 * np.clip(np.log2((F + 1) / 500), 0, 4) / 10)), c(np.ones_like(ap2)), SR, FP), 500, 'high'); k = int(.016 * SR); y = y + wh * r(np.r_[np.zeros(k), w_[:-k]])
    if gr: d = pw.synthesize(c(f2 * .5), c(sp), c(np.clip(ap2 + .15, 0, 1)), SR, FP); ph = np.cumsum(np.interp(np.arange(len(d)), np.arange(m) * SR * FP / 1000, np.where(v, h, 0.))) / SR; y = y * (1 - .30 * gr * (1 + np.cos(np.pi * ph))) + gr * r(np.tanh(d / (np.abs(d).max() + 1e-9) * 3))
    return y
def intake(d=.40, g=.014): k = int(d * SR); x = flt(rng.standard_normal(k), [900, 4200], 'band') + .6 * flt(rng.standard_normal(k), [1500, 2100], 'band'); e = np.sin(np.pi * np.arange(k) / k) ** 1.5 * (.4 + .6 * np.arange(k) / k); return x / np.abs(x).max() * e * g * 2.2
def write(k, y, lufs=-16):
    y = np.r_[np.zeros(int(.03 * SR)), y, np.zeros(int(.12 * SR))]; w = wave.open(S + f'out/{k}_raw.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y / np.abs(y).max() * 30000).astype('<i2').tobytes()); w.close()
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', S + f'out/{k}_raw.wav', '-af', f'highpass=f=105,acompressor=threshold=-20dB:ratio=2.6:attack=6:release=120,loudnorm=I={lufs}:TP=-1.5', '-ar', '32000', '-ac', '1', S + f'out/{k}.wav'], check=True)
def cut(x): a = np.abs(x) > .012; i = np.flatnonzero(a); return x[max(0, i[0] - 900):i[-1] + 2600]
def line(tts, k, sp=0):
    st = STYLE[style(k)]; x = cut(tts.say(LINES[k], (1.02 if st is STYLE['cri'] else .86) + sp)); y = age(*parts(np.r_[np.zeros(1200), x, np.zeros(2400)]), st); y = y / np.abs(y).max() * .8
    return np.r_[intake(), y] if st[9] else y
def steady(ap, a, b): i = np.arange(a, b); k = ap[a:b, 8:90].mean(1); return i[k <= np.quantile(k, .6)]                 # the frames where the voice is fullest
TUNE = [(0, 1), (0, 1), (0, 1), (2, 1), (3, 2), (2, 2), (0, 1), (3, 1), (2, 1), (2, 1), (0, 4)]; MID = [(2, 1), (2, 1), (2, 1), (2, 1), (-4, 2), (-4, 2), (2, 1), (0, 1), (-1, 1), (-4, 1), (-5, 4)]
def hum(tts, beat=.60, base=207.6):
    """she sings "Au clair de la lune" to herself, in a minor key, la la la"""
    f, sp, ap = parts(np.r_[np.zeros(1200), cut(tts.say('', .8, 'lˈa. lˈa. lˈa.')), np.zeros(2400)]); v = f > 0; ed = np.flatnonzero(np.diff(np.r_[0, v.astype(int), 0])); runs = [(a, b) for a, b in zip(ed[::2], ed[1::2]) if b - a > 24]; a, b = runs[0]; on = np.arange(a, a + 16); st_ = steady(ap, a + 20, b - 10); SP = []; AP = []; HZ = []; prev = None
    for ph in (TUNE, TUNE, MID, TUNE):
        for j, (s, d) in enumerate(ph):
            k = int(beat * d * 1000 / FP * (1 + .05 * rng.standard_normal())); end = j in (5, 10); body = k - (34 if end else 0); walk = np.clip(np.round(np.cumsum(rng.choice([-1, 0, 1], body)) + len(st_) / 2), 0, len(st_) - 1).astype(int) if body > 16 else np.zeros(body, int); ix = np.r_[on, st_[walk]][:body]; e = np.ones(body); e[-14:] = np.linspace(1, .03 if end else .42, 14); e[:6] = np.linspace(.42, 1, 6); e *= np.interp(np.arange(body), [0, 25, body], [.8, 1, .62]) ** 1
            hz = base * 2 ** (s / 12); g = np.full(body, hz); z = min(18, body); g[:z] = np.linspace((prev or hz * .94) * .35 + hz * .65, hz, z); g[-10:] *= np.linspace(1, .975, 10); prev = hz; SP += [sp[ix] * (e ** 2)[:, None], np.full((k - body, sp.shape[1]), 1e-13)]; AP += [ap[ix], np.ones((k - body, sp.shape[1]))]; HZ += [g, np.zeros(k - body)]
    SP, AP, HZ = np.concatenate(SP), np.concatenate(AP), np.concatenate(HZ); q = np.where(HZ > 0, HZ, 200); return age(HZ, SP, AP, (200, 1, .024, .34, 1., 1.06, -1.5, .16, 0, 0), own=lambda t: q[:len(t)] if len(q) >= len(t) else np.r_[q, np.full(len(t) - len(q), 200)])
def shriek(tts):
    """when she sees you"""
    f, sp, ap = parts(np.r_[np.zeros(1200), cut(tts.say('', .8, 'ˈa! ˈa!')), np.zeros(2400)]); v = f > 0; ed = np.flatnonzero(np.diff(np.r_[0, v.astype(int), 0])); a, b = max(zip(ed[::2], ed[1::2]), key=lambda r: r[1] - r[0]); st_ = steady(ap, a + 6, b - 6); n = 250; ix = st_[np.clip(np.round(np.cumsum(rng.choice([-1, 0, 1], n)) + len(st_) / 2), 0, len(st_) - 1).astype(int)]; e = np.interp(np.arange(n), [0, 8, 150, n - 1], [.15, 1, .9, .01])
    hz = np.interp(np.arange(n), [0, 26, 70, 160, n - 1], [300, 610, 560, 480, 330]) * (1 + .02 * slow_noise(n, .03)); return age(np.full(n, 300.), sp[ix] * (e ** 2)[:, None], ap[ix], (420, 1, .05, .30, 1., .92, 3.2, .3, .55, 0), own=lambda t: np.interp(np.arange(len(t)), np.arange(n), hz))
class Ear:
    """a speech recogniser: gives 0..1, how well the line is understood"""
    def __init__(s):
        import sherpa_onnx as so; s.R = so.OfflineRecognizer.from_whisper(encoder=WH + 'encoder.int8.onnx', decoder=WH + 'decoder.int8.onnx', tokens=WH + 'tokens.txt', language='fr', num_threads=2)
    def __call__(s, k):
        import difflib, re, unicodedata; nz = lambda t: ''.join(re.sub('[^a-z ]', '', unicodedata.normalize('NFD', t.lower().replace("'", ' ').replace('-', ' ')).encode('ascii', 'ignore').decode()).split())
        x = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', S + f'out/{k}.wav', '-f', 'f32le', '-ar', '16000', '-'], capture_output=True).stdout, '<f4'); q = s.R.create_stream(); q.accept_waveform(16000, np.r_[np.zeros(6000), x, np.zeros(9000)].astype('f')); s.R.decode_stream(q); g = q.result.text; return difflib.SequenceMatcher(None, nz(LINES[k]), nz(g)).ratio(), g.strip()
if __name__ == '__main__':
    only = [a for a in sys.argv[1:] if a[0] != '-'] or [*LINES, 'hum', 'shriek']; tts = Kokoro(); ear = Ear() if '--check' in sys.argv else None; tot = []
    for k in only:
        loud = -18 if k == 'hum' else -13 if k == 'shriek' or style(k) == 'cri' else -16
        if k in ('hum', 'shriek'): write(k, (hum if k == 'hum' else shriek)(tts), loud); continue
        best = None
        for sp in (0, -.10, .08, -.18, -.05, .04) if ear else (0,):                       # several takes, the clearest one is kept
            y = line(tts, k, sp); write(k, y, loud)
            if not ear: break
            r, g = ear(k)
            if best is None or r > best[0]: best = (r, g, y)
            if r > .93: break
        if ear: write(k, best[2], loud); tot.append(best[0]); print(f'{k} {best[0]:.2f} {"" if best[0] > .85 else LINES[k] + "  ->  " + best[1]}')
    print(len(only), 'sounds', f'understood {np.mean(tot):.3f}' if tot else '')
