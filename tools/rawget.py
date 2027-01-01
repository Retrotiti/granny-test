import sys,os,re,ssl,urllib.request,concurrent.futures as cf
# usage: rawget.py repo namesfile outdir regex
repo,names,out,rx=sys.argv[1:5]
ctx=ssl.create_default_context(cafile='/root/.ccr/ca-bundle.crt')
L=[l for l in open(names).read().split('\n') if l and re.search(rx,l)]
def g(p):
    o=os.path.join(out,p)
    if os.path.exists(o) and os.path.getsize(o): return 0
    os.makedirs(os.path.dirname(o) or '.',exist_ok=True)
    for k in range(3):
        try: d=urllib.request.urlopen(f'https://raw.githubusercontent.com/{repo}/HEAD/'+urllib.request.quote(p),context=ctx,timeout=30).read(); open(o,'wb').write(d); return len(d)
        except Exception as e: err=e
    print('FAIL',p,err); return 0
with cf.ThreadPoolExecutor(24) as ex: print(repo,len(L),'files',round(sum(ex.map(g,L))/1e6,1),'MB')
