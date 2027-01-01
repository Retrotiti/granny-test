"""Writes in game/sw.js the list of the files of the game, with the fingerprint and the size of each. To run after any change in game/.
python offline.py          writes the list
python offline.py --check  only says whether the list is right"""
from paths import ROOT
import base64, hashlib, json, os, re, sys
G = ROOT + 'game/'; L = {}
for d, _, fs in sorted(os.walk(G)):
    for f in sorted(fs):
        p = os.path.join(d, f); r = os.path.relpath(p, G).replace(os.sep, '/')
        if r.startswith('snd/') or r == 'sw.js': continue                      # the single sounds are already inside data/sound.mp3
        b = open(p, 'rb').read(); L[r] = [base64.b64encode(hashlib.sha256(b).digest()).decode(), len(b)]
s = open(G + 'sw.js').read(); n = re.sub(r'const LIST = \{.*\};', lambda _: 'const LIST = {/*LIST*/' + json.dumps(L, separators=(',', ':'))[1:] + ';', s, count=1)
if '--check' in sys.argv: print('ok' if n == s else 'sw.js is out of date: run tools/offline.py'); sys.exit(n != s)
open(G + 'sw.js', 'w').write(n); print(len(L), 'files', round(sum(v[1] for v in L.values()) / 1e6, 1), 'MB')
