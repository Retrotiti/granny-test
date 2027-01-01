from paths import ROOT,WORK
import sys; sys.path.insert(0,ROOT+'tools')
from scene import *
import json; W={}; _s=open(ROOT+'tools/export.py').read(); _a=_s.index("    import layout as Lx"); _b=_s.index("    open(O+'world.bin'")
exec(_s[_a:_b].replace('\n    ','\n').strip()); json.dump(W['plan'],open(S+'plan.json','w'))
