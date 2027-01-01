"""Her clothes and hands. Cardigan, skirt and shoes: MakeHuman community (CC0), repainted. Apron, lace collar and brooch: made here."""
from mamie_parts import *
def item(n):
    d=json.load(open(W+f'items/{n}.json')); r=gzip.open(W+f'items/{n}.bin.gz').read(); l=d['layout']; g=lambda k:chunk(r,l[k]); ref=g('refs').reshape(-1,3); w=g('weights').reshape(-1,3).astype(float); o=g('offsets').reshape(-1,3).astype(float)
    sc=np.array([abs(N[d['scale'][a][0]][i]-N[d['scale'][a][1]][i])/d['scale'][a][2] for i,a in enumerate('xyz')]); P=(N[ref]*w[:,:,None]).sum(1)+o*sc; a_=np.zeros((len(P),len(bones)))
    for k in range(3):
        for j in range(4): np.add.at(a_,(np.arange(len(P)),J[ref[:,k],j]),np.abs(w[:,k])*WT[ref[:,k],j])
    s=g('source'); i=g('indices').reshape(-1,3); return dict(P=P[s],w=a_[s],uv=g('uv').reshape(-1,2),idx=i,n=normals(P,s[i])[s],delete=set(g('delete').tolist()))
sw,sk_,sh_=item('toigo_fisherman_sweater'),item('toigo_long_full_skirt'),item('toigo_mj_cloth_shoes')
for n,it in(('cardigan',sw),('skirt',sk_),('shoes',sh_)): part(n,it['P'],it['P'],it['uv'],it['idx'],it['w'],NA_=it['n'],NB_=it['n'],tex=n,double=True,alpha='b' if n=='skirt' else '')
# --- body under the cloth: neck, hands, shins. Hands get finer, and her dead fingers are longer
hid=sw['delete']|sk_['delete']|sh_['delete']; fb=~fface&~fin&~np.array([any(v in hid for v in t) for t in QF]); nkz=trunk&(N[QF].mean(1)[:,1]>3.95)&(np.abs(N[QF].mean(1)[:,0])<1.1); fb|=nkz&~fface; ok_=(hv|lg)[QF].any(1)|nkz; fb&=ok_; fb&=~((lab!=np.bincount(lab[hv[QF].all(1)]).argmax())&False)
ishand=hv[QF].all(1)&fb; neckf=nkz&fb
def sub_(f,lev=1):
    F=QF[f]; u,i=np.unique(F,return_inverse=True); F_=i.reshape(-1,4); T_=QT[f]; M=sp.eye(len(u)).tocsr(); Ut=sp.eye(len(VT)).tocsr()
    for _ in range(lev): p_,u2_,F_,T2,_=cc(F_,T_,M.shape[0],Ut.shape[0]); M=p_@M; Ut=u2_@Ut; T_=T2
    k=T_.ravel().astype(np.int64)*200000+F_.ravel(); _,x,v=np.unique(k,return_index=True,return_inverse=True); return u,M[F_.ravel()[x]],(Ut@VT)[T_.ravel()[x]],tri(v.reshape(-1,4)),F_.ravel()[x],F_,M
fn=['index','middle','ring','pinky','thumb']; HB_=N.copy(); hand_uv=None
for s_ in 'lr':
    for f_ in fn:
        b1,b3=bn[f'{f_}_01_{s_}'],bn[f'{f_}_03_{s_}']; h1,t3=bones[b1]['h'],bones[b3]['t']; d=t3-h1; L_=np.linalg.norm(d); d/=L_; w=acc[:,[bn[f'{f_}_0{i}_{s_}'] for i in(1,2,3)]].sum(1); t=((N-h1)@d).clip(0)/L_; ax_=h1+((N-h1)@d)[:,None]*d; thin=(N-ax_); kn=.80+.16*np.cos(t*3*2*np.pi)*(t<1); HB_+=w[:,None]*(d*(t*.42*L_)[:,None]+thin*(kn-1)[:,None]*(t>.05)[:,None])
u,Mh,uvh,ih,_,_,_=sub_(ishand,0); hx=(Mh@acc[u]); kk=~np.isin(hx.argmax(1),[bn['lowerarm_l'],bn['lowerarm_r']]); hu0,hu1=uvh[kk].min(0),uvh[kk].max(0); print('hand uv',hu0.round(3),hu1.round(3)); part('hands',Mh@N[u],Mh@HB_[u],(uvh-hu0)/(hu1-hu0),ih,Mh@acc[u],tex='hands')
NB2=N.copy(); NB2[:]=B; u,Mn,uvn,inn,_,_,_=sub_(neckf); part('neck',Mn@A[u],Mn@B[u],(lambda p_:np.c_[np.arctan2(p_[:,0],p_[:,2]-.45)/(2*np.pi)+.5,(p_[:,1]-3.9)/1.2])(Mn@N[u]),inn,Mn@acc[u],Mn@jw[u],tex='neck',double=True)
legf=fb&lg[QF].all(1); u,i=np.unique(QF[legf],return_inverse=True); part('legs',N[u],N[u],N[u][:,:2]*[.15,.12]+[.5,1],tri(i.reshape(-1,4)),acc[u],tex='legs')
# nails: her own, then claws
NL=[];NW=[]
for s_ in 'lr':
    for f_ in fn:
        b=[bn[f'{f_}_0{i}_{s_}'] for i in(1,2,3)]; h3,t3=bones[b[2]]['h'],bones[b[2]]['t']; h1=bones[b[0]]['h']; d=t3-h3; d/=np.linalg.norm(d); w=acc[:,b[2]]>.6; cand=np.where(w)[0]; tip=cand[((N[cand]-h3)@d).argmax()]
        wr=bones[bn['hand_'+s_]]['h']; ix_,pk_=bones[bn['index_01_'+s_]]['h'],bones[bn['pinky_01_'+s_]]['h']; up=np.cross(ix_-wr,pk_-wr); up*=np.sign(up[1]); up/=np.linalg.norm(up)
        if f_=='thumb': up=(up*.6+np.array([0,.2,1])*.5); 
        up-=d*(up@d); up/=np.linalg.norm(up); sd=np.cross(up,d); rad=np.linalg.norm((N[cand]-h3)-((N[cand]-h3)@d)[:,None]*d,axis=1).max()*.80; full=np.linalg.norm(t3-h1)
        def nail(tp,len_,wd,point,curl):
            uu,vv=np.meshgrid(np.linspace(-1,1,7),np.linspace(0,1,8)); ww=wd*(1-point*SS(.35,1,vv)*.92); return (tp+(uu*ww)[...,None]*sd+((vv)*len_)[...,None]*d+((1-uu**2)*ww*.45+.012-curl*vv**2)[...,None]*up).reshape(-1,3)
        PT=N[tip]; PA=nail(PT-d*rad*1.15+up*rad*.45,rad*1.25,rad*.62,.12,.015); st=HB_[tip]; PB=nail(st-d*rad*1.15+up*rad*.40,rad*2.9,rad*.60,1.0,rad*.75); uv_=np.stack(np.meshgrid(np.linspace(0,1,7),np.linspace(0,1,8)),-1).reshape(-1,2); NL.append((PA,PB,uv_,grid(7,8),0.)); q_=np.zeros((56,len(bones))); q_[:,b[2]]=1; NW.append(q_)
a_,b_,u_,i_,_=join(NL); part('nails',a_,b_,u_,i_,np.vstack(NW),tex='nail',double=True,ro=.35)
# --- a smooth shell round her body, to lay the apron on
BODY=np.vstack([sw['P'],sk_['P']]); BW=np.vstack([sw['w'],sk_['w']]); tb=cKDTree(BODY); AX=lambda y:np.array([0,0,np.interp(y,[-7,-1,1,4.5],[.25,.35,.55,.55])])
torso=np.abs(BODY[:,0])<np.interp(BODY[:,1],[-7,-3,0,1,3.2,4.6],[9,9,9,1.3,1.28,1.25]); TB=BODY[torso]; cz=np.interp(TB[:,1],[-7,-1,1,4.5],[.25,.35,.55,.55]); tp=np.arctan2(TB[:,0],TB[:,2]-cz); tr=np.hypot(TB[:,0],TB[:,2]-cz)
gp,gy=np.meshgrid(np.linspace(-np.pi,np.pi,181),np.linspace(-7.2,4.6,237)); R0=np.zeros(gp.shape)
ip=np.round((tp+np.pi)/(2*np.pi)*180).astype(int); iy=np.round((TB[:,1]+7.2)/11.8*236).astype(int).clip(0,236); np.maximum.at(R0,(iy,ip),tr); R0=np.maximum(R0,R0[:,::-1]); m=R0>0; R0=ndi.grey_dilation(R0,size=(5,7),mode=('nearest','wrap')); R0=fill(R0,R0>0); R1=ndi.gaussian_filter(R0,(3.5,4),mode=('nearest','wrap')); R1=np.maximum(R1,ndi.gaussian_filter(R0,(1.2,1.6),mode=('nearest','wrap'))-.01)
def shell(ph,y,h=.04): r=ndi.map_coordinates(R1,[(y+7.2)/11.8*236,(ph+np.pi)/(2*np.pi)*180],order=1,mode='nearest')+h; return np.stack([r*np.sin(ph),y,r*np.cos(ph)+np.interp(y,[-7,-1,1,4.5],[.25,.35,.55,.55])],-1)
def wof(P,src=BODY,w=BW,t=tb): d,i=t.query(P.reshape(-1,3),k=5); k=1/(d+.02); k/=k.sum(1,keepdims=True); return (w[i]*k[...,None]).sum(1)
AP=[];AW=[]
def piece(P,uv_,I): P=P.reshape(-1,3); AP.append((P,P,uv_.reshape(-1,2),I,0.)); AW.append(wof(P))
WY=.62; nu,nv=61,56; U,Vv=np.meshgrid(np.linspace(-1,1,nu),np.linspace(0,1,nv)); wid=np.interp(Vv,[0,.1,1],[.95,1.02,1.12]); y=WY-Vv*5.35-.18*(1-U**2)*Vv; P=shell(U*wid,y,.055+.035*np.sin(U*13+np.sin(U*4)*1.5)*Vv**.6+.05*SS(.9,1,Vv)*np.sin(U*60)*.5); piece(P,np.stack([.5+U*.5,1-Vv],-1)*[.70,.70],grid(nu,nv))   # skirt of the apron
nv=26; nu=33; U,Vv=np.meshgrid(np.linspace(-1,1,nu),np.linspace(0,1,nv)); y=WY+Vv*2.85; wid=np.interp(Vv,[0,1],[.60,.80]); P=shell(U*wid,y,.045+.01*np.sin(U*9)*Vv); piece(P,np.stack([(.5+U*.5)*.46,Vv*.30+.70],-1),grid(nu,nv))  # bib
nu=121; U,Vv=np.meshgrid(np.linspace(-np.pi,np.pi,nu),np.linspace(0,1,5)); P=shell(U,WY-.17+Vv*.34,.085); piece(P,np.stack([U/np.pi*.35+.35,Vv*.04+.66-.0],-1)*[1,0]+np.stack([0*U,.945+.05*Vv],-1)*[1,1],grid(nu,5))  # waistband
# straps with a frill, over the shoulders and down the back
ts=cKDTree(sw['P'])
for s_ in(1,-1):
    c=[]; 
    for k,t in enumerate(np.linspace(0,1,40)):
        if t<.5: a=t/.5; c.append([s_*(.58+.22*a),3.45+1.15*a,1.9*(1-a)+.45*a])
        else: a=(t-.5)/.5; c.append([s_*(.80-.55*a),4.60-3.9*a,.45-1.2*a])
    c=np.array(c); d,i=ts.query(c,k=6); k=1/(d+.05); k/=k.sum(1,keepdims=True); sp_=(sw['P'][i]*k[...,None]).sum(1); sn=(sw['n'][i]*k[...,None]).sum(1); sn/=np.linalg.norm(sn,axis=1,keepdims=True); sp_=ndi.gaussian_filter1d(sp_,2.2,axis=0)+sn*.055; t_=np.gradient(sp_,axis=0); t_/=np.linalg.norm(t_,axis=1,keepdims=True); sd=np.cross(t_,sn); sd/=np.linalg.norm(sd,axis=1,keepdims=True); sd*=np.sign((sd*[s_,0,0]).sum(1))[:,None]; f=lambda a:np.stack([np.interp(np.linspace(0,39,160),np.arange(40),a[:,k]) for k in range(3)],1); sp_,sn,sd=f(sp_),f(sn),f(sd); l=np.linspace(0,1,160); fr_=np.sin(np.pi*np.clip(l*1.25,0,1))**.5
    w_=np.array([-.12,0,.12,.20,.32,.42]); hh=np.array([0,.012,.0,.03,.05,.05]); wav=np.array([0,0,0,.3,1,1.4]); P=np.stack([sp_+sd*(w_[j] if j<3 else .12+(w_[j]-.12)*fr_)[:,None] if j>=3 else sp_+sd*w_[j] for j in range(6)],1)+sn[:,None]*(hh+wav*.045*np.sin(l*150)[:,None]*fr_[:,None])[...,None]; P[:,3:,1]-=.05*wav[3:]*fr_[:,None]*.6
    U,Vv=np.meshgrid(np.linspace(0,1,6),l); piece(P,np.stack([.74+U*.24,Vv],-1),grid(6,160))
a_,b_,u_,i_,_=join(AP); part('apron',a_,b_,u_,i_,np.vstack(AW),tex='apron',double=True,alpha='ab')
# --- lace collar, in two rounded halves
CP=[];CW_=[]; sp3=sw['P'][sw['P'][:,1]>2.6]; an_=np.arctan2(sp3[:,0],sp3[:,2]-.60); rd_=np.hypot(sp3[:,0],sp3[:,2]-.60); yg=np.linspace(4.66,2.7,50); pg=np.linspace(-np.pi,np.pi,91); RR=np.zeros((50,91))
for a_i,y_ in enumerate(yg):
    for b_i,p_ in enumerate(pg): da=np.abs((an_-p_+np.pi)%(2*np.pi)-np.pi); k=(da<.16)&(np.abs(sp3[:,1]-y_)<.09)&(rd_<1.5); RR[a_i,b_i]=rd_[k].max() if k.any() else np.nan
for b_i in range(91): c=RR[:,b_i]; g_=~np.isnan(c); RR[:,b_i]=np.maximum.accumulate(np.interp(np.arange(50),np.where(g_)[0],c[g_]))
RR=ndi.gaussian_filter(RR,(1.1,1.5),mode=('nearest','wrap')); AL=np.vstack([np.zeros(91),np.cumsum(np.hypot(np.diff(RR,axis=0),np.diff(yg)[:,None]),0)])
for s_ in(1,-1):
    nu,nv=72,12; U,Vv=np.meshgrid(np.linspace(0,1,nu),np.linspace(0,1,nv)); ph=s_*(.055+U*(np.pi-.055)); ln=.52*np.clip(np.sin(np.pi*np.clip(U*.93+.07,0,1)),0,1)**.40*(1-.10*U); P=np.zeros(U.shape+(3,))
    for b_i in range(nu):
        x_=(ph[0,b_i]+np.pi)/(2*np.pi)*90; i0=int(min(x_,89)); f_=x_-i0; al=AL[:,i0]*(1-f_)+AL[:,i0+1]*f_; rr_=RR[:,i0]*(1-f_)+RR[:,i0+1]*f_; l=Vv[:,b_i]*ln[0,b_i]+.02; r_=np.interp(l,al,rr_); y_=np.interp(l,al,yg); w_=.045+.022*np.sin(U[0,b_i]*52)*Vv[:,b_i]**2+.03*(1-Vv[:,b_i])**3; P[:,b_i]=np.stack([(r_+w_*.8)*np.sin(ph[0,b_i]),y_+w_*.7,.60+(r_+w_*.8)*np.cos(ph[0,b_i])],-1)
    CP.append((P.reshape(-1,3),P.reshape(-1,3),np.stack([U,1-Vv],-1).reshape(-1,2),grid(nu,nv),0.)); CW_.append(wof(P))
a_,b_,u_,i_,_=join(CP); part('collar',a_,b_,u_,i_,np.vstack(CW_),tex='collar',double=True,alpha='ab')
fz=a_[(np.abs(a_[:,0])<.10)&(a_[:,2]>.6)]; bc=np.array([0,fz[:,1].max()-.10,fz[:,2].max()-.03]); print('brooch',bc.round(2)); uu,vv=np.meshgrid(np.linspace(0,2*np.pi,25),np.linspace(0,1,7)); tl=.35; P=np.stack([.115*vv*np.cos(uu),.15*vv*np.sin(uu),.045*np.sqrt(np.clip(1-vv**2,0,1))],-1).reshape(-1,3); P=np.stack([P[:,0],P[:,1]*np.cos(tl)+P[:,2]*np.sin(tl),-P[:,1]*np.sin(tl)+P[:,2]*np.cos(tl)],1)+bc+[0,0,.06]; part('brooch',P,P,np.stack([.5+.5*(vv*np.cos(uu)),.5+.5*(vv*np.sin(uu))],-1).reshape(-1,2),grid(25,7),wof(P[:1]).repeat(len(P),0),tex='brooch',ro=.25,double=True)
if __name__=='__main__':
    for s in parts: print(s['name'],len(s['pos']),len(s['idx']),round(outward(s),2),end=' | ')
    pickle.dump(parts,open(S+'m_parts.pkl','wb')); pickle.dump(dict(bones=bones,ground=ground),open(S+'m_bones.pkl','wb')); print('\ntris',sum(len(s['idx']) for s in parts))
