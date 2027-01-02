"""The very light music that never stops under the house -> game/data/m_fond.mp3
Made only with numpy (no instrument file): rubbed glass, two notes that grate, and a broken music box that remembers bits of "Au clair de la lune" in minor.
Everything is written on a circle of 56 seconds, so the loop has no seam. Nothing here may sound like a step or a breath: the player must not mistake it for Mamie.
usage: python3 tools/fond.py"""
from paths import ROOT
import subprocess, re, numpy as np
SR = 44100; L = 56; N = SR * L; t = np.arange(N) / SR; rng = np.random.default_rng(5); OUT = ROOT + 'game/data/m_fond.mp3'
f0 = lambda m: round(440 * 2 ** ((m - 69) / 12) * L) / L                   # rounded so that every tone closes the circle
pan = lambda x, p: np.c_[x * np.cos((p + 1) * np.pi / 4), x * np.sin((p + 1) * np.pi / 4)]; slow = lambda k, ph=0: np.sin(2 * np.pi * (k * t / L + ph)); mix = np.zeros((N, 2)); dry = np.zeros((N, 2))
def put(x, at, g, p, to): i = (int(at * SR) + np.arange(len(x))) % N; np.add.at(to, i, pan(x, p) * g)
# 1. the house hums: A and E with their upper tones, so that a phone can play them too; each pair beats slowly
for m, g, p in ((45, .9, -.3), (52, .62, .35), (57, .5, 0)):
    for cents, ph in ((-5, .1), (6, .6)):
        f = f0(m + cents / 100); x = sum(a * np.sin(2 * np.pi * f * h * t + 2 * np.pi * rng.random()) * (1 + .5 * slow(2 + h % 3, rng.random())) for h, a in ((1, 1), (2, .55), (3, .34), (4, .2), (5, .11), (6, .07))); mix += pan(x * (.62 + .38 * slow(7 if m == 45 else 5, ph)), p) * g * .055
# 2. rubbed glass: (start, length, note, loudness, side). The pairs half a tone apart are what makes one uneasy
for at, d, m, g, p in ((1, 9, 69, .8, -.5), (6, 8, 70, .62, .1), (16, 9, 76, .55, .5), (19.5, 8, 77, .48, .2), (28, 9, 74, .6, -.4), (33, 9, 68, .7, .4), (37, 7, 69, .55, -.1), (44, 10, 75, .5, -.5), (47, 9, 69, .7, .3), (52, 7, 81, .26, .6)):
    k = np.arange(int(d * SR)) / SR; vib = .0022 * np.sin(2 * np.pi * 4.3 * k + m) * np.clip(k / 3, 0, 1); ph = 2 * np.pi * 440 * 2 ** ((m - 69) / 12) * (k + np.cumsum(vib) / SR - .0009 * k * k / d); env = np.sin(np.pi * k / d) ** 2 * (1 + .12 * np.sin(2 * np.pi * 5.1 * k)); put((np.sin(ph) + .22 * np.sin(2.005 * ph) + .09 * np.sin(3.01 * ph) + .03 * np.sin(4.2 * ph)) * env, at, g * .15, p, mix)
# 3. the music box: it starts the tune, slows down, forgets, and ends on a wrong note
for at, m, g in ((10.5, 81, 1), (11.6, 81, .8), (12.8, 81, .85), (14.2, 83, .9), (29.5, 84, .9), (31.4, 83, .75), (40.5, 81, .9), (41.9, 84, .7), (43.5, 83, .75), (45.4, 83, .55), (48.1, 82, .8)):
    k = np.arange(int(3.2 * SR)) / SR; f = 440 * 2 ** ((m - 69 + rng.normal(-.06, .07)) / 12); x = sum(a * np.sin(2 * np.pi * f * h * k) * np.exp(-k / T) for h, a, T in ((1, 1, 1.0), (2.01, .30, .55), (3.93, .20, .22), (6.3, .10, .09))) * np.clip(k / .004, 0, 1); put(x, at, g * .085, .45 * np.sin(at), mix); put(x, at, g * .02, .45 * np.sin(at), dry)
# 4. far away, air in an empty corridor
F = np.fft.rfftfreq(N, 1 / SR); air = np.fft.irfft(np.fft.rfft(rng.standard_normal((N, 2)), axis=0) * np.exp(-((np.log2(np.maximum(F, 1) / 620)) ** 2) / .18)[:, None], N, axis=0); air /= np.abs(air).max(); mix += air * ((.5 + .5 * slow(3, .2)) * .07)[:, None]
# a large empty house around it, also on the circle
k = np.arange(int(5 * SR)) / SR; ir = rng.standard_normal((len(k), 2)) * (np.exp(-k * 1.5) * np.clip(k / .03, 0, 1))[:, None]; ir = np.r_[ir, np.zeros((N - len(k), 2))]; R = np.fft.rfft(ir, axis=0) * (1 / (1 + (F / 2600) ** 2))[:, None]; R /= np.sqrt((np.fft.irfft(R, N, axis=0) ** 2).sum(0)); y = .5 * mix + 1.0 * np.fft.irfft(np.fft.rfft(mix, axis=0) * R, N, axis=0) + dry
y = np.fft.irfft(np.fft.rfft(y, axis=0) * ((F / 70) ** 4 / (1 + (F / 70) ** 4))[:, None], N, axis=0)
def write(g):
    z = y * g; z = np.r_[z[-int(.15 * SR):], z, z[:int(.3 * SR)]]; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '80k', OUT], input=z.astype('<f4').tobytes(), check=True); return float(re.findall(r'I:\s+(-[\d.]+)', subprocess.run(['ffmpeg', '-hide_banner', '-i', OUT, '-af', 'ebur128=framelog=quiet', '-f', 'null', '-'], capture_output=True, text=True).stderr)[-1])
g = .5 / np.abs(y).max(); g *= 10 ** ((-18 - write(g)) / 20); lu = write(g); pk = np.abs(y * g).max(); print(f'm_fond.mp3 {L} s, {lu} LUFS, peak {pk:.2f}'); assert pk < .95, 'too loud'
