"""Heights + colours of both faces, baked; then every part of her, saved for the viewer and for the game."""
from mamie_paint import *
import time; t0=time.time()
def say(*a): print(f'{time.time()-t0:5.1f}s',*a,flush=True)
fA,bA=wrinkles(False); R_.bit_generator.state=np.random.default_rng(5).bit_generator.state; fB,bB=wrinkles(True)
def crease(f,b,af,ab): # a valley with soft swollen sides
    return -af*blur(f,.0012)-ab*blur(b,.0022)+af*.9*blur(f,.006)+ab*1.25*blur(b,.014)+ab*.5*blur(b,.03)
cut1,p1,n1,w1=tear(1,.040,rag=.22); cut2,p2,n2_,w2=tear(-1,.013,rag=.25,seed=8); cut=np.minimum(cut1,cut2); seam=new()
for s in(1,-1): stroke(seam,TEAR[s],.0042,1,both=False,taper=(.02,.35),jit=.0025) if s>0 else stroke(seam,[(-x,y) for x,y in TEAR[-1]],.0042,1,both=False,taper=(.02,.35),jit=.0025)
# maps in the picture
tk=lambda c:take(c)
HA=crease(fA,bA,.0065,.0125); HB=crease(fB,bB,.0105,.0235)
# dead: skin pulled and hanging, edges of the cut curl out, hollows
edge=np.where(cut>0,np.exp(-cut/.020),1.); HB=HB*(1-.75*np.exp(-np.clip(cut,0,1)/.03))+.030*np.exp(-np.clip(cut-.004,0,1)/.013)*(cut>0)-.012*np.exp(-((cut-.045)/.02)**2)
ST=stitch_points(0,0); pk=new(); [splat(pk,np.array([p]),np.array([.0075*K]),np.ones(1)) for ab in ST for p in ab]; HB=HB-.020*pk+.012*blur(pk,.012)*2
HA=HA-.0045*blur(seam,.0015)+.003*blur(seam,.01)
say('drawn')
hA=tk(HA); hB=tk(HB); cT=tk(cut); eR=np.hypot((aX-EX)*.86,(Y-EY+.005)*1.12); lid=SS(.115,.165,eR)
# hollow sockets and temples, lines of the skull
front=SS(.5,.9,Z)*SS(-.1,.25,NZ); hB-=.055*front*lid*np.exp(-((aX-EX+.01)/.20)**2-((Y-EY-.035)/.125)**2)*SS(.13,.2,eR+.03); hB-=.035*front*lid*np.exp(-((aX-EX+.02)/.19)**2-((Y-EY+.13)/.07)**2)
hB-=.045*np.exp(-((aX-.62)/.13)**2-((Y-6.05)/.20)**2)*(Z>.5); hB-=.05*np.exp(-((aX-.50)/.13)**2-((Y-5.22)/.17)**2)*(Z>.6)*SS(.0,.06,cT)
d1,i1=worley(PP,5200,1); say('cells')
cell=np.clip((d1[...,1]-d1[...,0])/d1[...,0].mean(),0,1.2); nF=fbm(PP,9,5,1); nM=fbm(PP,3.2,5,2); nS=fbm(PP,28,4,3); nX=fbm(PP,70,3,4)
g=np.random.default_rng(2).standard_normal((RES,RES)).astype(np.float32); pore=cv2.GaussianBlur(g,(0,0),1.15); pore/=pore.std(); pore2=cv2.GaussianBlur(g[::-1],(0,0),2.2); pore2/=pore2.std()
por=np.clip(pore-.9,0,3)*.55+np.clip(pore2-1.1,0,2)*.5
hA+=-.0012*por+.0035*(nS-.5)+.0016*(nX-.5)-.0006*(1-SS(.0,.20,cell)); hB+=-.0018*por+.012*(nS-.5)+.005*(nX-.5)-.0016*(1-SS(.0,.22,cell))*SS(.45,.62,nF)+.016*(nF-.5)
# peeling: dead patches with a lifted edge, darker raw skin below
pe=nF+.35*(nM-.5)+.16*(nS-.5)+.05*(nX-.5); away=SS(.10,.2,eR); peel=SS(.625,.640,pe)*away*(Y>4.9); rim=np.exp(-((pe-.622)/.012)**2)*away; hB+=-.0085*peel+.0060*rim
vB=veins(260,[sh(.47,5.76)+(.35,),sh(.45,5.70)+(-.5,),sh(.40,5.62)+(-1.3,),sh(.22,5.62)+(-1.7,),sh(.40,5.93)+(1.1,),sh(.2,6.02)+(1.5,),sh(-.47,5.76)+(2.8,),sh(-.45,5.70)+(3.7,),sh(-.42,5.62)+(4.3,),sh(-.24,5.62)+(4.9,),sh(-.40,5.93)+(2.1,),sh(-.15,6.02)+(1.7,),(1.15,5.9,2.0),(-1.1,5.95,1.2),(.55,4.72,1.2),(-.5,4.72,1.9),(.25,4.70,1.5),(-.2,4.7,1.7),(1.0,4.9,1.4),(-1.05,4.9,1.8)],L=.85,w=.0062,bend=.30,split=.20,seed=4)
vT=tk(vB); hB+=.0095*tk(blur(vB,.004))
say('sculpted')
# ---- onto the mesh: big forms move the points, the rest goes to the normal map
p1_=P1; uv1=uvL1; nP=p1_.shape[0]
vu=np.zeros((nP,2)); vu[F1.ravel()]=uv1[Ft1.ravel()]
def atv(im,s=2.0): im=ndi.gaussian_filter(im,s); return ndi.map_coordinates(im,[(1-vu[:,1])*RES-.5,vu[:,0]*RES-.5],order=1,mode='nearest')
mx_=mask; hA=np.where(mask,hA,0); hB=np.where(mask,hB,0); hA=fill(hA,mask); hB=fill(hB,mask)
kA,kB=atv(hA),atv(hB)
def resid(h,k): im,_=raster(uvL1,tri(Ft1),k[:,None].astype(np.float64),tri(F1),RES); return h-fill(im,mask)[...,0]
def nmap(h,P):
    q=fill(raster(uvL1,tri(Ft1),P.astype(np.float64),tri(F1),RES)[0],mask); px=np.linalg.norm(np.gradient(q,axis=1),axis=2); py=np.linalg.norm(np.gradient(q,axis=0),axis=2); px=np.clip(ndi.gaussian_filter(px,12),5e-4,.02); py=np.clip(ndi.gaussian_filter(py,12),5e-4,.02)
    gy,gx=np.gradient(h); n=np.dstack([-gx/px,gy/py,np.ones_like(h)]); n/=np.linalg.norm(n,axis=2,keepdims=True); return n
# mouths: B's lips are pulled back from the teeth
from scipy.sparse.csgraph import dijkstra
e_=np.sort(np.stack([F0,np.roll(F0,-1,1)],2).reshape(-1,2),1); ue,ce=np.unique(e_,axis=0,return_counts=True); GR=sp.csr_matrix((np.linalg.norm(N[us][ue[:,0]]-N[us][ue[:,1]],axis=1),(ue[:,0],ue[:,1])),(len(us),len(us)))
be=ue[ce==1]; lv=np.unique(be); lv=lv[(np.abs(N[us][lv,0])<.24)&(N[us][lv,1]>5.1)&(N[us][lv,1]<5.22)&(N[us][lv,2]>1.5)]; cl=lv[N[us][lv,0].argmax()]; cr=lv[N[us][lv,0].argmin()]
bg=sp.coo_matrix((np.ones(len(be)),(be[:,0],be[:,1])),(len(us),len(us))).tocsr(); keepv=np.ones(len(us)); keepv[[cl,cr]]=0; bg=sp.diags(keepv)@bg@sp.diags(keepv); lb=connected_components(bg,False)[1]; gs=[lv[lb[lv]==k] for k in np.unique(lb[lv[(lv!=cl)&(lv!=cr)]])]; gs=sorted([g for g in gs if len(g)>5],key=lambda g:N[us][g,1].mean()); print('lips',[len(g) for g in gs],[N[us][g,1].mean().round(3) for g in gs])
dU=dijkstra(GR,False,gs[1],min_only=True); dL=dijkstra(GR,False,gs[0],min_only=True)
def lipmove(P,u=.036,l=.034):
    q=N[us]; ax=np.abs(q[:,0]); r=np.minimum(dU,dL); w=np.exp(-(r/.10)**2)*SS(.24,.15,ax)*(q[:,2]>1.2); k=np.clip((dL-dU)/.02,-1,1); o=np.zeros_like(P); o[:,1]=np.where(k>0,u,l)*k*w*(1+.5*q[:,0]/.2); o[:,2]=-.010*w; return o
Ah=A[us].copy(); Bh=B[us].copy(); wj=jw[us]; Bh+=jaw(Bh,wj,4.2,.008); Bh+=lipmove(Bh)
# the cut opens: what is above goes up, what is below goes down
pa=P1@Ah; pb=P1@Bh; q=P1@N[us]; cu=atv(cT,1.); 
def sidecut(s,c,amp):
    pts=curve([(x*s,y) for x,y in TEAR[s]],60); k=cKDTree(pts); d,i=k.query(q[:,:2]); up=q[:,1]-pts[i][:,1]; t=i/len(pts); return amp*np.sign(up)*np.exp(-(d/.10)**2)*SS(0,.03,np.abs(up))*np.sin(np.pi*np.clip(t*.85+.12,0,1))*(q[:,2]>.6)*(q[:,0]*s>.12)
op=sidecut(1,cut1,.030)+sidecut(-1,cut2,.008); pb[:,1]+=op
na,nb_=normals(pa,F1),normals(pb,F1); pa=pa+na*kA[:,None]; pb=pb+nb_*kB[:,None]; na,nb_=normals(pa,F1),normals(pb,F1)
NMA=nmap(resid(hA,kA),pa); NMB=nmap(resid(hB,kB),pb); say('normals')
save=lambda a,n:Image.fromarray((np.asarray(a).clip(0,1)*255+.5).astype(np.uint8)).save(S+n,compress_level=1)
save(NMA*.5+.5,'m_head_na.png'); save(NMB*.5+.5,'m_head_nb.png')
# ---- colours
sk=np.asarray(Image.open(W+'textures/skin_old_caucasian_female.jpg').convert('RGB')).astype(np.float32)/255; C0=np.dstack([ndi.map_coordinates(sk[...,k],[(1-ou[...,1])*2048-.5,ou[...,0]*2048-.5],order=1,mode='nearest') for k in range(3)])
hair_=SS(.0,.10,Y-(6.38-.55*np.abs(X)**1.5-np.where(Z<1.0,(1.0-Z)*1.1,0))+.03*(nF-.5)*4)*1.  # where hair grows
fo=mask&(Y>6.0)&(Y<6.22)&(aX<.3)&(Z>1.2); skin=C0[fo].mean(0); print('skin',skin.round(3)); C0=np.where((hair_>.02)[...,None],skin*(.94+.12*(nS[...,None]-.5)),C0); C0=C0*(1-SS(.0,.25,hair_)[...,None])+skin*(.95+.1*(nS[...,None]-.5))*SS(.0,.25,hair_)[...,None]
def over(A_,c,m): m=np.clip(m,0,1)[...,None]; return A_*(1-m)+np.array(c)*m
def mul(A_,c,m): m=np.clip(m,0,1)[...,None]; return A_*(1-m+np.array(c)*m)
creA=np.clip(tk(blur(bA,.0025))*1.1+tk(blur(fA,.0015))*.7,0,1); creB=np.clip(tk(blur(bB,.0035))*1.2+tk(blur(fB,.002))*.8,0,1)
lips=front*np.exp(-np.maximum(np.abs(Y-MY-.004)-.018,0)**2/.018**2)*SS(.245,.17,aX); spots=SS(.70,.76,fbm(PP,15,3,9)+.03*(nS-.5))*SS(.35,.6,nM)
# A
a=C0*np.array([1.03,.985,.95]); a=mul(a,[1.05,.80,.76],.75*front*np.exp(-((aX-.42)/.17)**2-((Y-5.42)/.13)**2)*(.75+.5*nF)); a=mul(a,[1.03,.84,.80],.55*front*np.exp(-(np.hypot(X,(Y-5.37)*.9)/.13)**2)); a=mul(a,[.90,.72,.70],.50*front*np.exp(-((aX-EX)/.18)**2-((Y-EY+.03)/.09)**2)); a=mul(a,[.86,.60,.55],creA*.62); a=mul(a,[.80,.62,.50],spots*.55)
a=mul(a,[1.,.62,.62],lips*.72); a*=(.94+.12*nS[...,None])*(1-.05*por[...,None]); a=mul(a,[1.05,.72,.70],SS(.60,.75,fbm(PP,24,3,15))*.20*front); a=mul(a,[.72,.47,.44],np.exp(-((eR-.118)/.016)**2)*front*.5)
a=mul(a,[.70,.50,.47],tk(blur(seam,.002))*.55)
# B
gB=C0.mean(2,keepdims=True); b=gB*np.array([.80,.785,.73]); b=mul(b,[.74,.66,.82],SS(.45,.62,nM)*.85); b=mul(b,[.86,.93,.76],SS(.52,.70,fbm(PP,4.5,4,21))*.45); b=mul(b,[.66,.56,.62],SS(5.35,4.75,Y+.25*(nM-.5))*.75)
b=mul(b,[.30,.20,.25],front*np.exp(-((aX-EX+.01)/.215)**2-((Y-EY-.005)/.165)**2)*(.80+.4*(nF-.5))); b=mul(b,[1.1,.34,.28],np.exp(-((eR-.120)/.020)**2)*front*.8); b=mul(b,[.50,.44,.44],creB*.85)
b=mul(b,[.34,.34,.46],np.clip(vT*1.15,0,1)*.70); b=mul(b,[.62,.60,.74],np.clip(tk(blur(vB,.010))*2.2,0,1)*.45)
b=over(b,[.33,.19,.165],peel*(.55+.6*(nS-.5))); b=mul(b,[1.28,1.24,1.1],rim*.6); b*=(1-.11*por[...,None])*(.86+.28*nS[...,None]); b=mul(b,[.45,.36,.30],spots*.6)
b=mul(b,[.36,.20,.22],lips*.85); b=mul(b,[.60,.52,.46],(1-SS(.0,.2,cell))*.12)
# blood, old and new, round the cut, running down from it and from the mouth
dr=new(); r=np.random.default_rng(9)
for s,n in((1,15),(-1,5)):
    c=curve(TEAR[s],100)
    for _ in range(n): x,y=c[r.integers(0,70)]; x*=s; l=.08+.42*r.random()**1.5; q_=on([x],[y])[0]; m=int(l*K); xs=q_[0]+np.cumsum(r.normal(0,.22,m))*1.0+s*np.linspace(0,-.06*l*K,m); ys=q_[1]+np.arange(m); w_=(.0045+.006*r.random())*K*np.linspace(1,.55,m); w_[-int(.02*K):]*=1.35; splat(dr,np.stack([xs,ys],1),w_,np.linspace(1,.75,m))
for x in(-.10,-.02,.07,.13): l=.10+.22*r.random(); q_=on([x],[5.125])[0]; m=int(l*K); splat(dr,np.stack([q_[0]+np.cumsum(r.normal(0,.2,m)),q_[1]+np.arange(m)],1),np.linspace(.008,.0045,m)*K,np.ones(m))
DR=SS(.35,.62,tk(dr)+.25*(nX-.5)); sm=SS(.55,.15,cT/.11+.9*(nF-.5)+.5*(nS-.5))*(cT>0); nearcut=np.exp(-np.clip(cT,0,1)/.014)
b=over(b,[.16,.022,.016],sm*.72); b=over(b,[.105,.010,.009],DR*.93); b=over(b,[.30,.035,.028],nearcut*.85); b=over(b,[.055,.008,.008],SS(.008,.0,cT)*.9)
wet=np.clip(np.maximum(np.maximum(DR,nearcut),.55*sm)+.6*np.exp(-((eR-.118)/.018)**2)*front+.35*lips,0,1)
pkT=tk(pk); b=mul(b,[.42,.20,.20],np.clip(tk(blur(pk,.012))*3,0,1)*.8); b=over(b,[.05,.008,.008],pkT*.95); a=mul(a,[.80,.62,.60],pkT*.35)
# scalp and stray roots
a=mul(a,[.97,.95,.94],hair_*.5); b=mul(b,[.72,.66,.66],hair_*.6)
# brows: fine white hairs, almost gone when dead
def brow(n,seed,drop=0):
    im=new(); r=np.random.default_rng(seed)
    for s in(1,-1):
        for _ in range(n): u=r.random(); x=.13+.31*u; y=5.90+.055*np.sin(u*2.7)-.03*u+r.normal(0,.011); an=1.15-1.15*u+r.normal(0,.18); l=.035+.035*r.random(); stroke(im,[(s*x,y),(s*(x+np.cos(an)*l*.5),y+np.sin(an)*l*.5),(s*(x+np.cos(an)*l),y+np.sin(an)*l*.75)],.0016,.55+.45*r.random(),both=False,taper=(0,.6),jit=.001)
    return tk(im)
brA,brB=brow(190,31),brow(45,32); a=over(a,[.74,.70,.66],brA*.85); b=over(b,[.46,.44,.40],brB*.8)
a=(a*.90).clip(0,1); b=b.clip(0,1); hole=np.clip(.5+cT/.006*.5,0,1)   # .5 = edge of the cut
save(np.dstack([a,np.clip(.55-.25*lips+.1*(nS-.5),0,1)]),'m_head_a.png'); save(np.dstack([b,hole]),'m_head_b.png'); save(wet,'m_head_w.png'); say('painted')
# the flesh just below the cheek, with a smaller, ragged opening
cf=tk(tear(1,.026,rag=.55,seed=21)[0]); cf2=tk(tear(-1,.0045,rag=.5,seed=22)[0]); cf=np.minimum(cf,cf2)
fib=fbm(np.stack([X*9+Y*5,Y*3-X*2.2,Z*3],-1),4,4,44); fl=np.array([.30,.040,.034])*(.45+1.1*fib[...,None]); fl=over(fl,[.52,.33,.16],SS(.62,.72,fib)*.35); fl=over(fl,[.05,.004,.004],SS(.02,-.004,cf)*.85)
save(np.dstack([fl.clip(0,1),np.clip(.5+cf/.006*.5,0,1)]),'m_flesh.png'); hF=.012*fib; 
np.savez(S+'m_head.npz',pa=pa,pb=pb,na=na,nb=nb_,F=F1,Ft=Ft1,uv=uvL1,q=q,jw=P1@wj,us=us); pickle.dump(dict(P1=P1,F0=F0,gs=gs,us=us,lip=(lipmove(Bh),),ST=ST),open(S+'m_p1.pkl','wb')); say('saved')
