"""Mamie's voice -> wav in work/voice/out
1. The Piper voice "siwis" (French, CC BY 4.0) speaks the line, several takes.  2. WORLD ages it: trembling pitch, breath, lower mouth, slower
vowels, longer silences, a growl under the shouts.  ONLY THE VOWELS are touched: a stretched or blurred consonant is what made words sound wrong.
3. Four speech recognisers listen to every take; the one they all understand is kept.  python tools/voice.py [names] [--all: print every line]
Needs work/dl/pip/vits-piper-fr_FR-siwis-medium (tts-models), work/dl/wh (whisper base, small) and work/dl/ears (parakeet-tdt-0.6b-v3-int8,
streaming-zipformer-fr-2023-04-14), all from the sherpa-onnx releases.  "shriek" (the cry when she sees you) still comes from Kokoro: work/dl/kok."""
from paths import ROOT, WORK
import os, sys, wave, subprocess, numpy as np
from scipy.signal import butter, sosfilt
S = WORK + 'voice/'; K = WORK + 'dl/kok/kokoro-multi-lang-v1_0/'; SR = 24000; FP = 5.; os.makedirs(S + 'out', exist_ok=True)
LINES = dict(c1="Qui est là, dans ma maison ?", c2="J'ai entendu quelque chose.", c3="C'est toi, mon petit ?", c4="C'était quoi, ce bruit ?", c5="Il y a quelqu'un ?",
  s1="Je sais que tu es là.", s2="Sors de là, mon trésor.", s3="Mamie va te trouver.", s4="Tu ne peux pas te cacher longtemps.", s5="Toujours la même cachette.", s6="Viens, mon petit. Viens voir Mamie.", s7="Je sens ton odeur.",
  h1="Ah ! Te voilà !", h2="Reviens ici !", h3="Je te vois !", h4="Viens voir Mamie !", h5="Ne cours pas dans ma maison !", h6="Je vais t'attraper !", h7="Je te tiens !",
  l1="Où es-tu passé ?", l2="Personne ne sort de ma maison.", l3="Je te retrouverai.", n1="Qui a ouvert cette porte ?", n2="Qui a touché à ma lumière ?", n3="On a touché à mes affaires.",
  m1="Je t'entends respirer.", m2="Parle plus fort, mon petit.", m3="Mamie t'entend bien, tu sais.", m4="Je connais cette voix.", d1="Tu ne m'échapperas pas deux fois.", k1="Il est l'heure de dormir.", k2="Bonne nuit, mon petit.", k3="Mamie est très fâchée.",
  a1="Il fait froid, ce soir.", a2="Où sont mes lunettes ?", a3="La maison est si calme.", a4="La soupe va refroidir.", a5="Ils sont tous partis.", a6="Personne ne vient jamais me voir.",
  z1="Aïe ! Petit monstre.", w1="Qui a volé ma lumière ?", e1="Non ! Ne me laisse pas seule !", i1="Bienvenue chez Mamie.")
#            speed  pitch range tremble breath slow pause  mouth tilt  whisper growl intake
OLD = dict(calme=(1.06, 166, 1.20, .024, .20, 1.16, 1.7, 1.05, 0., .10, 0., 0), cherche=(1.08, 157, 1.28, .026, .24, 1.22, 1.9, 1.05, 0., .14, .05, 1), murmure=(1.06, 149, 1.12, .024, .34, 1.26, 2.0, 1.06, .3, .24, 0., 1), cri=(.98, 238, 1.30, .020, .16, 1.06, 1.2, 1.00, 1.4, .08, .22, 0))
style = lambda k: 'cri' if k[0] in 'hze' else 'murmure' if k[0] in 'mwk' or k in ('i1', 'a5', 'a6') else 'cherche' if k[0] in 'sld' else 'calme'
SAY = dict(s2="Sors de là. Mon trésor.")                                                         # said with a longer silence than written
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
class Piper:
    def __init__(s):
        import json, onnxruntime as ort; from piper_tts.phonemize_espeak import EspeakPhonemizer
        m = WORK + 'dl/pip/vits-piper-fr_FR-siwis-medium/fr_FR-siwis-medium.onnx'; j = json.load(open(m + '.json')); s.I = j['phoneme_id_map']; s.sr = j['audio']['sample_rate']; s.E = EspeakPhonemizer(); s.o = ort; s.S = ort.InferenceSession(m)
    def ph(s, t): return ' '.join(''.join(q) for q in s.E.phonemize('fr', t)).replace('iʲ ', 'i ')          # "Mamie-y-est": no extra sound between two words
    def say(s, p, speed=1.08, noise=.5, width=.7):
        ids = [*s.I['^'], *s.I['_']]
        for c in p: ids += [*s.I[c], *s.I['_']] if c in s.I else []
        ids += s.I['$']; y = s.S.run(None, {'input': np.array([ids], 'i8'), 'input_lengths': np.array([len(ids)], 'i8'), 'scales': np.array([noise, speed, width], 'f4')})[0].ravel().astype('f8')
        from scipy.signal import resample_poly; return resample_poly(y, 160, 147)                          # 22050 -> 24000
def old(x, st):
    """the young voice x, aged"""
    import pyworld as pw; from scipy.ndimage import minimum_filter1d as mn, gaussian_filter1d as ga
    _, pitch, rg, trem, br, slow, pause, mouth, tilt, wh, gr, _ = st; f, sp, ap = parts(x); n = len(f); e = 10 * np.log10(sp.sum(1) + 1e-12); e -= e.max()
    vow = ga(mn(((f > 0) & (e > -24)).astype(float), 5), 2.)                                               # 1 in the middle of a vowel, 0 on a consonant
    still = ga(mn((e < -42).astype(float), 11), 2.); still[:np.argmax(e > -35)] = 0; still[n - np.argmax(e[::-1] > -35):] = 0
    rate = 1 + (slow - 1) * 1.5 * vow + (pause - 1) * 2.2 * still; on = np.flatnonzero(f > 0); last = np.arange(n) > on[-1] - 46; rate += .28 * last * vow    # the last word drags
    c = np.cumsum(rate); q = np.interp(np.arange(0, c[-1]), c, np.arange(n)); v = f[np.clip(np.round(q).astype(int), 0, n - 1)] > 0; g = at(np.interp(np.arange(n), on, f[on]), q); sp = np.exp(at(np.log(sp + 1e-16), q)); ap = at(ap, q); w = at(vow, q); m = len(q)
    mean = np.exp(np.log(g[v]).mean()); h = pitch * (g / mean) ** rg * (1 + w * trem * (1 + .3 * slow_noise(m, .5)) * np.sin(2 * np.pi * np.cumsum(5.2 + .4 * slow_noise(m, .4)) * FP / 1000) + .008 * slow_noise(m, .25) + .004 * ga(rng.standard_normal(m), 1))
    d = np.diff(np.r_[0, (w > .9).astype(int), 0]); runs = [(a, b) for a, b in zip(np.flatnonzero(d > 0), np.flatnonzero(d < 0)) if b - a > 24]
    if runs and m > 260 and st[0] > 1: a, b = runs[rng.integers(len(runs))]; h[a + 4:a + 22] *= 1 + .13 * np.hanning(18)       # the voice cracks, once, inside a long vowel
    h = np.clip(h, 70, 600); F = np.linspace(0, SR / 2, sp.shape[1]); src = np.clip(F * mouth, 0, SR / 2) / (SR / 2) * (sp.shape[1] - 1); i0 = src.astype(int); i1 = np.minimum(i0 + 1, sp.shape[1] - 1); r_ = src - i0
    sp = np.exp(np.log(sp[:, i0] + 1e-16) * (1 - r_) + np.log(sp[:, i1] + 1e-16) * r_); ap = ap[:, i0] * (1 - r_) + ap[:, i1] * r_
    eq = -4 * (1 - sm(120, 300, F)) + 1.8 * np.exp(-((np.log2(F + 1) - np.log2(1150)) / .42) ** 2) + 1.6 * np.exp(-((np.log2(F + 1) - np.log2(3000)) / .35) ** 2) + tilt * np.clip(np.log2((F + 1) / 800), 0, 3); sp = sp * 10 ** (eq / 10)
    b = (w * np.clip(br * (1 + .25 * slow_noise(m, .12)), 0, .8))[:, None] * (.08 + .92 * sm(500, 4200, F)); ap2 = np.clip(1 - (1 - ap) * (1 - b), 1e-4, 1); C = lambda a: np.ascontiguousarray(a, 'f8'); f2 = np.where(v, h, 0.)
    sp = sp * (np.clip(1 + w * (.06 * slow_noise(m, .04) + .07 * np.sin(2 * np.pi * 5.2 * np.arange(m) * FP / 1000 + 1)), .6, 1.4) ** 2)[:, None]
    y = pw.synthesize(C(f2), C(sp), C(ap2), SR, FP); lev = np.sqrt((y ** 2).mean()) + 1e-9; r = lambda a: a / (np.sqrt((a ** 2).mean()) + 1e-9) * lev; W = np.interp(np.arange(len(y)), np.arange(m) * SR * FP / 1000, w)
    if wh: y = y + wh * W * r(flt(pw.synthesize(np.zeros(m), C(sp), C(np.ones_like(ap2)), SR, FP), 900, 'high'))
    if gr: z = pw.synthesize(C(f2 * .5), C(sp), C(ap2), SR, FP); y = y * (1 - .2 * gr * W) + gr * W * r(np.tanh(z / (np.abs(z).max() + 1e-9) * 3))
    return y
def intake(d=.40, g=.011): k = int(d * SR); x = flt(rng.standard_normal(k), [900, 4200], 'band') + .6 * flt(rng.standard_normal(k), [1500, 2100], 'band'); e = np.sin(np.pi * np.arange(k) / k) ** 1.5 * (.4 + .6 * np.arange(k) / k); return x / np.abs(x).max() * e * g * 2.2
def write(k, y, lufs=-16):
    y = np.r_[np.zeros(int(.03 * SR)), y, np.zeros(int(.12 * SR))]; w = wave.open(S + f'out/{k}_raw.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y / np.abs(y).max() * 30000).astype('<i2').tobytes()); w.close()
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', S + f'out/{k}_raw.wav', '-af', f'highpass=f=105,acompressor=threshold=-20dB:ratio=2.6:attack=6:release=120,loudnorm=I={lufs}:TP=-1.5', '-ar', '32000', '-ac', '1', S + f'out/{k}.wav'], check=True)
def cut(x): a = np.abs(x) > .012; i = np.flatnonzero(a); return x[max(0, i[0] - 900):i[-1] + 2600]
def line(tts, k, take=0):
    st = OLD[style(k)]; x = cut(tts.say(tts.ph(SAY.get(k, LINES[k])), st[0] * (1, 1.08, .94)[take % 3], (.45, .6)[take % 2])); y = old(np.r_[np.zeros(1200), x / np.abs(x).max() * .8, np.zeros(2400)], st); y = y / np.abs(y).max() * .8
    return np.r_[intake(), np.zeros(int(.16 * SR)), y] if st[-1] else y                                    # a real silence after the breath: glued to the word, it sounded like "et"
def steady(ap, a, b): i = np.arange(a, b); k = ap[a:b, 8:90].mean(1); return i[k <= np.quantile(k, .6)]                 # the frames where the voice is fullest
def shriek(tts):
    """when she sees you"""
    f, sp, ap = parts(np.r_[np.zeros(1200), cut(tts.say('', .8, 'ˈa! ˈa!')), np.zeros(2400)]); v = f > 0; ed = np.flatnonzero(np.diff(np.r_[0, v.astype(int), 0])); a, b = max(zip(ed[::2], ed[1::2]), key=lambda r: r[1] - r[0]); st_ = steady(ap, a + 6, b - 6); n = 250; ix = st_[np.clip(np.round(np.cumsum(rng.choice([-1, 0, 1], n)) + len(st_) / 2), 0, len(st_) - 1).astype(int)]; e = np.interp(np.arange(n), [0, 8, 150, n - 1], [.15, 1, .9, .01])
    hz = np.interp(np.arange(n), [0, 26, 70, 160, n - 1], [300, 610, 560, 480, 330]) * (1 + .02 * slow_noise(n, .03)); return age(np.full(n, 300.), sp[ix] * (e ** 2)[:, None], ap[ix], (420, 1, .05, .30, 1., .92, 3.2, .3, .55, 0), own=lambda t: np.interp(np.arange(len(t)), np.arange(n), hz))
class Ears:
    """speech recognisers: 0..1, how well each one understands the line"""
    def __init__(s):
        import sherpa_onnx as so, glob; w = lambda z: (lambda p: so.OfflineRecognizer.from_whisper(encoder=p + 'encoder.int8.onnx', decoder=p + 'decoder.int8.onnx', tokens=p + 'tokens.txt', language='fr', num_threads=2))(WORK + f'dl/wh/sherpa-onnx-whisper-{z}/{z}-')
        p = WORK + 'dl/ears/sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8/'; d = WORK + 'dl/ears/sherpa-onnx-streaming-zipformer-fr-2023-04-14/'; q = lambda n: glob.glob(d + n + '*avg-9*model.onnx')[0]
        s.off = [w('small'), w('base'), so.OfflineRecognizer.from_transducer(encoder=p + 'encoder.int8.onnx', decoder=p + 'decoder.int8.onnx', joiner=p + 'joiner.int8.onnx', tokens=p + 'tokens.txt', num_threads=2, model_type='nemo_transducer')]
        s.on = so.OnlineRecognizer.from_transducer(tokens=d + 'tokens.txt', encoder=q('encoder'), decoder=q('decoder'), joiner=q('joiner'), num_threads=2, decoding_method='modified_beam_search')
    @staticmethod
    def sound(t):
        """same sound = same spelling: an ear is not marked down for a silent letter"""
        import re, unicodedata; t = re.sub(' +', ' ', re.sub('[^a-z ]', ' ', unicodedata.normalize('NFD', t.lower().replace('œ', 'oe')).encode('ascii', 'ignore').decode().replace("'", ' '))).strip()
        for a, b in (('mamy|mami|m amie|ma mye|mamye', 'mamie'), ('est tu', 'es tu'), ('m aura pas', 'm auras pas'), ('seul', 'seule'), ('t entends', 't entend'), ('fachee?s?', 'fache'), ('ail|ai(?= petit)', 'aie'), ('sort(?= de la)', 'sors'), ('reviens?t?', 'reviens'), ('viens?t?', 'viens'), ('passe[ers]?', 'passe'), ('touche[ers]?', 'touche'), ('partie?s?', 'partis')): t = re.sub(rf'\b(?:{a})\b', b, t)
        return t.replace(' ', '')
    def __call__(s, k):
        import difflib; x = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', S + f'out/{k}.wav', '-f', 'f32le', '-ar', '16000', '-'], capture_output=True).stdout, '<f4'); x = np.r_[np.zeros(6000), x, np.zeros(12000)].astype('f'); h = []
        for R in s.off: q = R.create_stream(); q.accept_waveform(16000, x); R.decode_stream(q); h.append(q.result.text.strip())
        q = s.on.create_stream(); q.accept_waveform(16000, x); q.input_finished()
        while s.on.is_ready(q): s.on.decode_stream(q)
        h.append(s.on.get_result(q).strip().lower()); return [difflib.SequenceMatcher(None, s.sound(LINES[k]), s.sound(t), autojunk=False).ratio() for t in h], h
if __name__ == '__main__':
    only = [a for a in sys.argv[1:] if a[0] != '-'] or [*LINES]; tot = []
    if 'shriek' in only: write('shriek', shriek(Kokoro()), -13); only.remove('shriek')
    tts, ears = (Piper(), Ears()) if only else (0, 0)
    for k in only:
        loud = -13 if style(k) == 'cri' else -16; best = None
        for take in range(12):                                                                # several takes, the one every ear understands is kept
            y = line(tts, k, take); write(k, y, loud); r, h = ears(k); q = np.mean(r) + .5 * min(r)
            if best is None or q > best[0]: best = (q, r, h, y)
            if q > 1.495: break
        write(k, best[3], loud); tot.append(best[1]); print(f'{k} {np.mean(best[1]):.2f} {min(best[1]):.2f} take {take + 1}', LINES[k], best[2] if min(best[1]) < .97 or '--all' in sys.argv else '', flush=True)
    if tot: print(len(tot), 'lines, understood', np.round(np.mean(tot, 0), 3), 'by each ear,', round(float(np.mean(tot)), 3), 'in all')
