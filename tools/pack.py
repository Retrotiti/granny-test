"""Puts every sound of game/snd into one file: game/data/sound.mp3 + sound.json"""
from paths import ROOT
import glob, os, json
def pack():
    b = bytearray(); ix = {}
    for p in sorted(glob.glob(ROOT + 'game/snd/*.mp3')):
        d = open(p, 'rb').read(); b += bytes(-len(b) % 4); ix[os.path.basename(p)[:-4]] = [len(b), len(d)]; b += d
    open(ROOT + 'game/data/sound.mp3', 'wb').write(b); json.dump(ix, open(ROOT + 'game/data/sound.json', 'w'), separators=(',', ':')); return f'{len(ix)} sounds, {len(b)//1000} kB'
if __name__ == '__main__': print(pack())
