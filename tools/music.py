"""Composes and renders the music of the game -> game/data/m_*.mp3
Everything is written here note by note and played by fluidsynth with the FluidR3 instruments (MIT licence).
Leitmotiv: "La berceuse de Mamie", our own tune (theme.py), the one that Mamie hums in the house.
usage: python music.py [piece ...]"""
from paths import ROOT, WORK
from theme import TUNE, CHORDS
import sys, os, subprocess, wave, numpy as np, mido
from scipy.signal import butter, sosfilt, fftconvolve
SR = 44100; SF = '/usr/share/sounds/sf2/FluidR3_GM.sf2'; TMP = WORK + 'music/'; os.makedirs(TMP, exist_ok=True); OUT = ROOT + 'game/data/'
rng = np.random.default_rng(11); db = lambda d: 10 ** (d / 20)
flt = lambda x, f, kind, n=2: sosfilt(butter(n, f, kind, fs=SR, output='sos'), x, axis=0); lp = lambda x, f, n=2: flt(x, f, 'low', n); hp = lambda x, f, n=2: flt(x, f, 'high', n); bp = lambda x, a, b: flt(x, [a, b], 'band')
N = {n: i for i, n in enumerate(['C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'G#', 'A', 'Bb', 'B'])}
def n(s): return N[s[:-1]] + 12 * (int(s[-1]) + 1)                      # 'A4' -> 69
def play(prog, notes, name, bends=(), rng_semi=12, gain=.5, drums=False):
    """notes: (start s, length s, pitch (may be fractional), velocity). Returns stereo sound."""
    m = mido.MidiFile(ticks_per_beat=960); tr = mido.MidiTrack(); m.tracks.append(tr); ev = []; ch = 9 if drums else 0
    for t, d, p, v in notes: q = int(round(p)); ev += [(max(0, t), 1, mido.Message('note_on', channel=ch, note=q, velocity=int(max(1, min(127, v))))), (max(0, t) + d, 0, mido.Message('note_off', channel=ch, note=q))]
    for t, s in bends: ev.append((t, 0, mido.Message('pitchwheel', channel=ch, pitch=int(max(-8192, min(8191, s / rng_semi * 8192))))))
    tr.append(mido.MetaMessage('set_tempo', tempo=1000000)); tr.append(mido.Message('program_change', channel=ch, program=prog))
    for c, v in ((101, 0), (100, 0), (6, rng_semi), (38, 0), (7, 110)): tr.append(mido.Message('control_change', channel=ch, control=c, value=v))
    last = 0
    for t, _, e in sorted(ev, key=lambda e: (e[0], e[1])): k = round(t * 960); tr.append(e.copy(time=k - last)); last = k
    f = TMP + name; m.save(f + '.mid'); subprocess.run(['fluidsynth', '-ni', '-q', '-g', str(gain), '-R', '0', '-C', '0', '-r', str(SR), '-F', f + '.wav', SF, f + '.mid'], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    w = wave.open(f + '.wav'); x = np.frombuffer(w.readframes(w.getnframes()), '<i2').reshape(-1, 2) / 32768.; w.close(); os.remove(f + '.wav'); return x
def hall(T=3.2, dark=3800, pre=.02, seed=1):
    r = np.random.default_rng(seed); k = int(T * SR); t = np.arange(k) / SR; x = r.standard_normal((k, 2)); a = lp(x, dark) * np.exp(-6.9 * t / T)[:, None] + .5 * lp(x, 600) * np.exp(-6.9 * t / (T * 1.35))[:, None]; a[:int(.004 * SR)] *= 0; a = np.r_[np.zeros((int(pre * SR), 2)), a]; return a / np.sqrt((a ** 2).sum(0))
def wet(x, ir, m): return np.c_[fftconvolve(x[:, 0], ir[:, 0]), fftconvolve(x[:, 1], ir[:, 1])] * m
class Mix:
    def __init__(s, L, tail=7): s.L = L; s.x = np.zeros((int((L + tail) * SR), 2))
    def add(s, x, g=0, pan=0, rev=None, m=.35, at=0):
        x = x * db(g); x = x * np.array([min(1, 1 - pan), min(1, 1 + pan)]); k = int(at * SR)
        for y in ([x] if rev is None else [x, wet(x, rev, m)]): e = min(len(s.x), k + len(y)); s.x[k:e] += y[:e - k]
    def phone(s, x, low):
        """a phone speaker hears almost nothing below 200 Hz: less deep bass, and its overtones instead"""
        b = lp(x, 170); h = np.tanh(b / (np.abs(b).max() + 1e-9) * 3.2); return hp(x - low * b, 36) + bp(h, 190, 900) * np.abs(b).max() * .22
    def loop(s, name, peak=.84, kb=112, drive=1., low=.6):
        """folds the tail back on the start so that it repeats without a seam; the file repeats its own beginning for .4 s"""
        k = int(s.L * SR); x = s.x[:k].copy(); t = s.x[k:]
        while len(t): c = t[:k]; x[:len(c)] += c; t = t[k:]
        w = int(SR); y = s.phone(np.r_[x[-w:], x, x[:w]], low)[w:-w]; x = np.tanh(y / np.abs(y).max() * drive); x = x / np.abs(x).max() * peak; save(name, np.r_[x, x[:int(.4 * SR)]], kb); r = lambda q: 20 * np.log10(np.sqrt((q ** 2).mean())); print(f'{name}: {s.L:.3f} s  level {r(x):.1f} dB, on a phone {r(hp(x, 250)):.1f} dB'); return x
    def once(s, name, dur, peak=.9, kb=112, drive=1.):
        x = s.x[:int(dur * SR)]; k = int(.5 * SR); x[-k:] *= np.linspace(1, 0, k)[:, None]; x = np.tanh(x / np.abs(x).max() * drive); x = x / np.abs(x).max() * peak; save(name, x, kb); print(f'{name}: {dur} s')
def save(name, x, kb):
    w = wave.open(TMP + name + '.wav', 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes()); w.close()
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', TMP + name + '.wav', '-b:a', f'{kb}k', OUT + 'm_' + name + '.mp3'], check=True)
def wow(x, depth=.0016, rate=.55, flut=.0004):                            # an old machine that does not turn quite round
    t = np.arange(len(x)) / SR; d = (np.sin(2 * np.pi * rate * t) + .5 * np.sin(2 * np.pi * rate * 1.73 * t + 1)) * depth / (2 * np.pi * rate) + flut / 40 * np.sin(2 * np.pi * 6.3 * t); q = (t + d) * SR; i = np.arange(len(x)); return np.c_[np.interp(q, i, x[:, 0]), np.interp(q, i, x[:, 1])]
def hum(v, a=.06): return v * (1 + a * rng.standard_normal())
def jit(a=.008): return a * rng.standard_normal()
def swell(x, pts): t = np.arange(len(x)) / SR; return x * np.interp(t, [p[0] for p in pts], [db(p[1]) for p in pts])[:, None]
def menu():
    """Berceuse: a broken music box alone, then the cellar wakes up under it, and the box ends alone"""
    b = 60 / 88; B = 3 * b; L = 32 * B; M = Mix(L, 9); big = hall(4.2, 3200, seed=2); far = hall(5.5, 1700, .05, 3); box = []; acc = []
    for rep in (0, 1):
        for bar, bt, d, p in TUNE:
            t = (rep * 16 + bar) * B + bt * b; slow = .018 * max(0, bar - 12) * (rep + .4) * bt; late = .05 * (bt == 2) + slow + jit(.012); k = n(p) + 12
            if rep and (bar, bt) in ((5, 0), (13, 0)): k += 1              # wrong notes the second time
            if rep and (bar, bt) in ((9, 2), (14, 1)): continue            # missing teeth
            box.append((t + late, 2.6, k, hum(88 if not bt else 72)))
            if d >= 2 and not rep and bar % 4 == 0: box.append((t + late + b, 2, k - 12, hum(40)))
            if rep and d >= 2: box.append((t + late + .06, 2, k + 12, hum(38)))
        for bar, ch in enumerate(CHORDS):
            if rep and bar >= 12: continue
            q = ch.split(); t = (rep * 16 + bar) * B; acc.append((t + jit(), 1.6, n(q[0]) + 12, hum(50))); acc += [(t + b * i + .03 + jit(), 1.1, n(q[i]) + 12, hum(35)) for i in (1, 2)]
    x = wow(play(10, box, 'box', gain=.7)); M.add(hp(lp(x, 6500), 180), 0, -.12, big, .42); M.add(hp(lp(wow(play(10, acc, 'acc', gain=.6), .002, .4), 4200), 200), 1, .18, big, .5)
    # below: double basses, cellos, a choir far away
    bass = [(8, 1, 'C2'), (9, 1, 'D2'), (10, 2, 'Bb1'), (12, 2, 'A1'), (14, 1, 'D2'), (15, 1, 'E2'), (16, 2, 'A1'), (18, 1, 'A1'), (19, 1, 'G#1'), (20, 1, 'F1'), (21, 1, 'C2'), (22, 1, 'E1'), (23, 1, 'A1'), (24, 1, 'C2'), (25, 1, 'D2'), (26, 2, 'Bb1'), (28, 3.6, 'Bb1')]
    M.add(swell(lp(play(43, [(a * B, d * B * 1.06, n(p), 60 + a // 2) for a, d, p in bass], 'bass', gain=.9), 900), [(0, -60), (8 * B, -14), (12 * B, -6), (20 * B, -2), (27.9 * B, 1), (31.8 * B, -14)]), -5, 0, big, .3)
    cel = [(a * B, d * B * 1.02, n(p), v) for a, d, ps, v in ((16, 1, 'E3 C3', 48), (17, 1, 'Eb3 C3', 50), (18, 1, 'E3 A2', 50), (19, 1, 'D3 B2', 52), (20, 1, 'F3 D3', 54), (21, 1, 'E3 C3', 54), (22, 1, 'D3 G#2', 56), (23, 1, 'E3 C3', 56), (24, 1, 'Eb3 G2', 60), (25, 1, 'F3 A2', 62), (26, 1, 'F3 D3', 66), (27, 1, 'E3 D3', 68)) for p in ps.split()]
    M.add(lp(play(48, cel, 'cel', gain=.7), 2400), -3, .1, big, .5)
    cho = [(a * B, d * B, n(p), v) for a, d, ps, v in ((20, 2, 'A3 F4', 54), (22, 2, 'B3 E4', 56), (24, 2, 'C4 G4', 62), (26, 2, 'Bb3 F4 E4', 68), (28, 4, 'Bb3 E4', 48)) for p in ps.split()]
    M.add(lp(play(52, cho, 'cho', gain=.7), 2600), -3, 0, far, .9)
    trm = [(24 * B, 4.05 * B, n('Eb5'), 44), (25 * B, 3.05 * B, n('E5'), 46), (26 * B, 2.05 * B, n('Bb5'), 48), (27 * B, 1.05 * B, n('B5'), 52)]
    M.add(swell(play(44, trm, 'trm', gain=.7), [(0, -60), (24 * B, -24), (27.9 * B, 0), (28.1 * B, 0)]), -7, .15, big, .5)
    M.add(play(47, [(27 * B + i * .065, .3, n('E2'), 24 + i * 2.1) for i in range(int(B / .065))] + [(28 * B, 3, n('Bb1'), 112)], 'timp', gain=.9), -6, 0, big, .4)
    M.add(play(14, [(0, 6, n('A2'), 42), (16 * B, 6, n('A2'), 46), (28 * B, 7, n('E3'), 70)], 'bell', gain=.8), -9, -.2, far, .9)
    k = int((L + 2) * SR); cr = np.zeros((k, 2)); pos = rng.integers(0, k - 400, 260)                          # dust on the record
    for p in pos: cr[p:p + 60] += np.exp(-np.arange(60) / rng.uniform(4, 16))[:, None] * rng.uniform(.1, 1) * rng.choice([-1, 1]) * np.array([1, rng.uniform(.5, 1)])
    M.add(hp(cr, 900), -33); M.add(bp(rng.standard_normal((k, 2)), 500, 3800), -56); M.loop('menu', .84, 128, 2.2, .62)
def amb1():
    """La maison: very low strings, a piano far away that nobody plays"""
    L = 44; M = Mix(L, 9); big = hall(5.2, 2200, .04, 5); low = [(0, 23, n('D1'), 66), (0, 23, n('D2'), 52), (22, 22.6, n('C#1'), 66), (22, 22.6, n('G2'), 46)]
    M.add(swell(lp(play(43, low, 'a1b', gain=.9), 500), [(0, -3), (11, 0), (22, -4), (33, 0), (44, -3)]), -8, 0, big, .4)
    M.add(swell(lp(play(44, [(6, 10, n('D4'), 34), (8, 9, n('Eb4'), 32), (28, 11, n('C#4'), 34), (30, 10, n('D4'), 34)], 'a1t', gain=.7), 2200), [(0, -12), (12, 0), (17, -12), (34, 0), (41, -12)]), -3, .25, big, .8)
    pn = [(3.1, 5, n('A5'), 40), (3.9, 5, n('Bb4'), 34), (13.4, 6, n('D2'), 48), (13.5, 6, n('G#5'), 36), (19.2, 5, n('E5'), 32), (26.3, 6, n('A4'), 38), (27.4, 6, n('G#4'), 34), (28.9, 6, n('D5'), 32), (37.6, 6, n('C#2'), 46), (38.2, 5, n('G5'), 34)]
    M.add(lp(wow(play(0, pn, 'a1p', gain=.8), .003, .35), 2600), 3, -.3, big, .95); M.add(lp(play(52, [(16, 9, n('A3'), 36), (17, 8, n('Bb3'), 34)], 'a1c', gain=.7), 1400), 0, .2, big, 1.1)
    M.loop('amb1', .8, 80, 1.6, .6)
def amb2():
    """Le grenier: pieces of the lullaby, lost behind a wall"""
    L = 46; M = Mix(L, 9); big = hall(5.8, 1800, .06, 7); b = .78; fr = [(2, [('A5', 0), ('E6', 2), ('Eb6', 3), ('C6', 5)]), (13, [('B5', 0), ('C6', 1), ('A5', 2.1), ('G#5', 3.2)]), (24.5, [('C6', 0), ('D6', 1.1), ('Eb6', 2.3), ('D6', 3.6), ('A5', 5.8)]), (35, [('A5', 0), ('E6', 2.2), ('E6', 3.6)])]
    M.add(lp(wow(play(10, [(t + o * b + jit(.03), 3, n(p), hum(60, .15)) for t, q in fr for p, o in q], 'a2m', gain=.8), .004, .3), 2300), 4, .35, big, 1.)
    M.add(swell(lp(play(43, [(0, 24, n('A1'), 58), (23, 23.5, n('G#1'), 60)], 'a2b', gain=.9), 420), [(0, -5), (12, 0), (23, -5), (35, 0), (46, -5)]), -8, 0, big, .4)
    M.add(swell(lp(play(49, [(8, 12, n('E3'), 40), (10, 10, n('F3'), 40), (29, 14, n('E3'), 40), (31, 12, n('Bb3'), 38)], 'a2s', gain=.7), 1500), [(0, -14), (15, 0), (20, -14), (37, 0), (44, -14)]), 0, -.3, big, .8)
    M.add(lp(play(53, [(19, 7, n('C5'), 34), (19.8, 6, n('B4'), 34), (40, 5, n('E4'), 32)], 'a2c', gain=.7), 1700), 0, .1, big, 1.2); M.loop('amb2', .8, 80, 1.6, .6)
def amb3():
    """Les derniers jours: the house breathes"""
    L = 42; M = Mix(L, 9); big = hall(5.5, 1900, .05, 9); M.add(swell(lp(play(43, [(0, 21, n('C1'), 72), (0, 21, n('F#1'), 64), (20.5, 22, n('B0'), 72), (20.5, 22, n('F1'), 64)], 'a3b', gain=.9), 380), [(0, -6), (6, 0), (12, -6), (18, 0), (24, -6), (30, 0), (36, -6), (42, -6)]), -7, 0, big, .4)
    M.add(swell(lp(play(52, [(4, 9, n('C3'), 52), (4, 9, n('C#3'), 50), (5, 8, n('G3'), 46), (24, 10, n('B2'), 54), (24, 10, n('C3'), 50), (26, 8, n('F#3'), 48)], 'a3c', gain=.8), 1500), [(0, -20), (9, 0), (14, -20), (30, 0), (36, -20)]), 2, .1, big, 1.)
    M.add(lp(play(116, [(t + o, 1.5, n('C2'), v) for t in (1, 8, 15, 22, 29, 36) for o, v in ((0, 46), (.42, 34))], 'a3d', gain=.9), 300), -3, 0, big, .6)
    for t, a, z, pn in ((10, 'E5', 7, .4), (31, 'Eb5', -8, -.4)): M.add(swell(lp(play(44, [(0, 6, n(a), 50), (0, 6, n(a) + 1, 46)], 'a3g', [(i * .05, z * (i / 110) ** 1.6) for i in range(111)], gain=.7), 3000), [(0, -22), (4, 0), (6, -16)]), -3, pn, big, .9, t)
    M.add(lp(wow(play(14, [(17.5, 5, n('F#3'), 38), (38.6, 5, n('C3'), 40)], 'a3t', gain=.8), .004, .4), 1600), 2, -.2, big, 1.); M.loop('amb3', .8, 80, 1.6, .6)
def tension():
    """Mamie is close: a cluster that trembles and a pulse that does not stop"""
    b = 60 / 96; L = 32 * b; M = Mix(L, 6); big = hall(3.4, 3200, seed=12); M.add(play(44, [(0, L / 2 + .3, n(p), 54) for p in ('E4', 'F4', 'Bb4')] + [(L / 2, L / 2 + .3, n(p), 58) for p in ('Eb4', 'E4', 'B4')], 't1', gain=.7), 0, .2, big, .5)
    M.add(lp(play(43, [(0, L / 2 + .2, n('E1'), 76), (L / 2, L / 2 + .2, n('Eb1'), 76)], 't2', gain=.9), 600), -6, 0, big, .3)
    M.add(play(45, [(i * b + jit(.006), .3, n(('E2', 'E2', 'F2', 'E2', 'Bb2', 'E2', 'F2', 'D2')[i % 8]) - (i >= 16), 92 if i % 4 == 0 else 62) for i in range(32)], 't3', gain=.9), 3, -.1, big, .35)
    M.add(lp(play(116, [(i * 4 * b, 1, n('E2'), 72) for i in range(8)] + [(i * 4 * b + .34, 1, n('E2'), 48) for i in range(8)], 't4', gain=.9), 500), -2, 0, big, .4)
    M.add(play(48, [(i * b, .18, n('E5') + (i // 8 % 2), 40) for i in range(32) if i % 8 in (3, 6, 7)], 't5', gain=.7), -1, .4, big, .6); M.loop('tension', .84, 96, 1.8)
def search():
    """She is searching the room: footsteps in the basses, a question in the violins"""
    b = 60 / 72; L = 24 * b; M = Mix(L, 6); big = hall(3.8, 2600, seed=14); M.add(play(45, [(i * b + jit(.008), .5, n(p), 80 if i % 2 == 0 else 58) for i, p in enumerate(('A1', 'C2', 'B1', 'Eb2', 'A1', 'C2', 'F2', 'E2') * 3)], 's1', gain=.95), 4, -.1, big, .45)
    M.add(lp(play(43, [(0, 8.1 * b, n('A1'), 62), (8 * b, 8.1 * b, n('G#1'), 62), (16 * b, 8.1 * b, n('A1'), 66)], 's2', gain=.9), 500), -8, 0, big, .3)
    M.add(swell(play(44, [(4 * b, 4 * b, n('E5'), 40), (5 * b, 3 * b, n('F5'), 40), (12 * b, 4 * b, n('D5'), 42), (13 * b, 3 * b, n('G#5'), 42), (20 * b, 4 * b, n('E5'), 44), (21 * b, 3 * b, n('Bb5'), 44)], 's3', gain=.7), [(0, -20), (4 * b, -20), (7 * b, 0), (8 * b, -20), (12 * b, -20), (15 * b, 0), (16 * b, -20), (20 * b, -20), (23.5 * b, 0), (24 * b, -6)]), 0, .3, big, .6)
    M.add(lp(wow(play(10, [(1.5 * b, 2, n('A5'), 50), (2.5 * b, 2, n('E6'), 44), (3.5 * b, 2, n('Eb6'), 46), (17.5 * b, 2, n('B5'), 46), (18.5 * b, 2, n('C6'), 50), (19.5 * b, 2, n('G#5'), 46)], 's4', gain=.8), .004, .5), 2600), 0, -.3, big, .9); M.loop('search', .84, 96, 1.7)
BEAT = 60 / 156
def chase():
    """She is behind you. 156 beats a minute, 16 bars. The brass plays the lullaby."""
    b = BEAT; B = 4 * b; L = 16 * B; M = Mix(L, 5); big = hall(2.2, 4200, .012, 21); rt = ['A', 'A', 'A', 'A', 'F', 'F', 'E', 'E', 'A', 'A', 'Bb', 'Bb', 'F', 'F', 'E', 'E']; ost = []; up = []
    for k, r in enumerate(rt):
        o = n(r + '1') + (12 if r in 'EF' and n(r + '1') < 29 else 0); pat = [0, 0, 1, 0, 0, 6, 0, 1] if k % 2 == 0 else [0, 0, 1, 0, 8, 7, 6, 1]
        for i, p in enumerate(pat): t = k * B + i * b / 2 + jit(.004); ost += [(t, .16, o + 12 + p, 118 if i in (0, 3, 6) else 92), (t, .16, o + 24 + p, 104 if i in (0, 3, 6) else 80)]
        if k >= 4:
            for i in range(16): up.append((k * B + i * b / 4, .09, n('E5') + [0, 1, 0, 5, 0, 1, 0, 6, 0, 1, 0, 5, 7, 6, 5, 1][i] + (0 if k < 8 else 0) - (1 if r == 'Bb' else 0), 98 if i % 4 == 0 else 70))
    M.add(play(48, ost, 'c1', gain=.8), 5, -.15, big, .22); M.add(play(43, [(t, d, p - 0, v) for t, d, p, v in ost[::2]], 'c1b', gain=.9), 1, .05, big, .18); M.add(play(48, up, 'c2', gain=.7), 2, .3, big, .3)
    hits = [(k * B + o * b, .22, p, v) for k in range(16) for o, v in ((0, 120), (1.5, 104), (3, 110)) for p in (n('A1'),)]; M.add(play(116, hits, 'c3', gain=1.), -1, 0, big, .28)
    M.add(play(47, [(k * B + o * b, .3, n(rt[k] + '2'), v) for k in range(16) for o, v in ((0, 118), (2.5, 88), (3.5, 100))], 'c4', gain=.9), -1, .1, big, .25)
    st = [(k * B + o * b, .28, n(p), 118) for k in range(0, 16, 2) for o, ch in ((0, ('A3', 'Bb3', 'E4')), (5.5, ('G#3', 'A3', 'Eb4'))) for p in ch]; M.add(play(61, st, 'c5', gain=.8), 0, -.25, big, .35)
    tune = [(0, 'A2', 2), (2, 'E3', 1), (3, 'Eb3', 1), (4, 'D3', 2), (6, 'F3', 1), (7, 'Bb2', 1), (8, 'C3', 2), (10, 'Eb3', 1), (11, 'C3', 1), (12, 'B2', 1), (13, 'C3', 1), (14, 'A2', 1), (15, 'G#2', .9)]; tb = [(8 * B + t * b * 2, d * b * 1.85, n(p) + q, 112) for t, p, d in tune for q in (0, 12)]; M.add(play(57, tb, 'c6', gain=.85), 2, .15, big, .35)
    for at in (3.5, 7.5, 11.5, 15.5): M.add(swell(play(44, [(0, 2 * b, n('B5') + q, 110) for q in (0, 1, 6)], 'c7', [(i * .02, 7 * (i / 38) ** 2) for i in range(39)], gain=.8), [(0, -14), (2 * b, 0)]), -5, .2, big, .4, at * B)
    M.add(play(0, [(k * 4 * B, 2.5, n(p), 118) for k in range(4) for p in ('A1', 'Bb1', 'E1')], 'c8', gain=.9), -2, 0, big, .3)
    t = np.arange(int((L + .1) * SR)) / SR; sub = np.zeros(len(t))
    for k in range(16): q = t - k * B; m = (q >= 0) & (q < 1); sub[m] += np.sin(2 * np.pi * (43 * q[m] + 14 * (1 - np.exp(-q[m] * 18)) / 18)) * np.exp(-q[m] * 5)
    M.add(np.c_[sub, sub], -12); M.loop('chase', .9, 128, 2.2, .5)
def chase2():
    """the same 16 bars, for when she can almost touch you"""
    b = BEAT; B = 4 * b; L = 16 * B; M = Mix(L, 5); big = hall(2.2, 5200, .012, 22)
    M.add(play(116, [(k * B + i * b / 2, .2, n('A1') + (i % 3 == 0) * 3, 112 if i in (0, 3, 6) else 70) for k in range(16) for i in range(8)], 'd1', gain=1.), 0, 0, big, .22)
    for k in range(0, 16, 2): M.add(swell(play(44, [(0, 2 * B, n(('E6', 'F6', 'F6', 'E6')[k // 2 % 4]) + q, 112) for q in (0, 1)], 'd2', [(i * .04, .6 * np.sin(i * 1.1)) for i in range(int(2 * B / .04))], gain=.75), [(0, -2), (B, -6), (2 * B, 0)]), -4, .25 if k % 4 else -.25, big, .4, k * B)
    M.add(play(0, [(k * B + o * b, .12, n(p), 108) for k in range(16) for o in (0, .5, 1, 1.5, 2, 2.5, 3, 3.5) for p in (('A5', 'Bb5') if (k // 2) % 2 == 0 else ('G#5', 'A5'))], 'd3', gain=.8), -7, -.3, big, .35)
    M.add(play(0, [(k * B + o * b, .09, 42 if o % 1 else 46, 88) for k in range(16) for o in np.arange(0, 4, .5)], 'd4', gain=.7, drums=True), -12, .1, big, .2); M.loop('chase2', .85, 112, 1.9, .5)
def seen():
    """she has just seen you"""
    M = Mix(4, 3); big = hall(2.6, 5200, .008, 31); k = 34; M.add(play(48, [(0, 1.9, n('E5') + q, 127) for q in (0, 1, 2, 6, 7, 11)], 'v1', [(i * .012, -9 * (1 - i / k) ** 2 if i < k else .5 * np.sin(i * .9)) for i in range(150)], gain=.9), 2, .2, big, .4)
    M.add(play(44, [(.02, 2.0, n('C6') + q, 127) for q in (0, 1, 6)], 'v2', [(i * .012, -12 * (1 - i / k) ** 2 if i < k else 0) for i in range(60)], gain=.9), 0, -.25, big, .4); M.add(play(61, [(.3, .9, n(p), 127) for p in ('A2', 'Bb2', 'E3', 'F3', 'B3')], 'v3', gain=.95), 2, 0, big, .4)
    M.add(play(47, [(.3, 2, n('A1'), 127), (.3, 2, n('E2'), 120)], 'v4', gain=1.), 2, 0, big, .4); M.add(play(0, [(.3, 2.4, n(p), 127) for p in ('A0', 'Bb0', 'A1', 'Bb1', 'E2')], 'v5', gain=1.), 2, 0, big, .35); M.add(play(116, [(.3, 1, n('E1'), 127), (.3, 1, n('A1'), 127)], 'v6', gain=1.), 3, 0, big, .3)
    t = np.arange(int(2.6 * SR)) / SR; q = np.clip(t - .3, 0, None); sub = np.where(t >= .3, np.sin(2 * np.pi * (38 * q + 40 * (1 - np.exp(-q * 14)) / 14)) * np.exp(-q * 2.2), 0); M.add(np.c_[sub, sub], -5); M.once('seen', 3.4, .96, 128, 2.2)
def lost():
    """she lost you: everything falls"""
    M = Mix(6, 3); big = hall(4.5, 2600, .03, 33); M.add(swell(play(48, [(0, 3.4, n(p), 84) for p in ('E4', 'F4', 'Bb4', 'A3')], 'l1', [(i * .05, -10 * (i / 60) ** 1.5) for i in range(61)], gain=.7), [(0, 0), (3, -18), (3.4, -40)]), -3, 0, big, .7); M.add(play(0, [(.1, 4, n('A1'), 92), (.1, 4, n('E1'), 90), (2.6, 3, n('A4'), 34)], 'l2', gain=.9), -1, 0, big, .7); M.once('lost', 5.6, .7, 96)
ALL = dict(menu=menu, amb1=amb1, amb2=amb2, amb3=amb3, tension=tension, search=search, chase=chase, chase2=chase2, seen=seen, lost=lost)
if __name__ == '__main__':
    for k in sys.argv[1:] or ALL: ALL[k]()
