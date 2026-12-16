import sys, json, os, numpy as np, cv2
from PIL import Image
from scipy import ndimage as ndi
sys.path.insert(0,'.'); from cfg import T; import fixes
JH=int(os.environ.get('JH','220'))
def jmask(p,NT=30,grow=False,nmax=246,smooth=0,peel=0):
    H,W,_=p.shape; img=np.ascontiguousarray(p.astype(np.uint8)[:,:,::-1])
    m=np.zeros((H,W),np.uint8); bgd=np.zeros((1,65),np.float64); fgd=np.zeros((1,65),np.float64)
    cv2.setRNGSeed(0)   # GrabCut's start is random; fix it so every run cuts the same
    cv2.grabCut(img,m,(4,4,W-8,H-8),bgd,fgd,6,cv2.GC_INIT_WITH_RECT)
    j=(m==1)|(m==3)
    lab,n=ndi.label(j); s=ndi.sum(j,lab,range(1,n+1)); j=lab==(np.argmax(s)+1)
    j=ndi.binary_fill_holes(j)
    bgc=np.median(p[~ndi.binary_dilation(j,iterations=6)].reshape(-1,3),0)
    lum=p.mean(2); sat=p.max(2)-p.min(2); bl=bgc.mean()
    if grow:   # add strongly coloured areas (e.g. a hem GrabCut dropped) that touch the jersey
        far=(np.sqrt(((p-bgc)**2).sum(2))>55)&(sat>40)|(lum>max(bl+25,230))   # 230: the light grey backdrop near the shoulders is not white trim
        fl,fn=ndi.label(far|(lum<70)); jd=ndi.binary_dilation(j,iterations=10)
        keep=set(np.unique(fl[jd&(far|(lum<70))]))-{0}
        j=ndi.binary_fill_holes(j|np.isin(fl,list(keep)))
    cs,_=cv2.findContours(j.astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    hull=np.zeros(j.shape,np.uint8); cv2.fillPoly(hull,[cv2.convexHull(np.vstack(cs))],1)
    ob=~ndi.binary_dilation(hull>0,iterations=4); rb=np.tile(bgc,(H,1)).astype(float)
    for y in range(H):
        if ob[y].sum()>20: rb[y]=np.median(p[y][ob[y]],0)
    rb=ndi.uniform_filter1d(rb,25,axis=0); rbl=rb.mean(1)[:,None]
    dd=np.sqrt(((p-rb[:,None,:])**2).sum(2))
    near=(hull>0)&(dd<NT)&~(lum>rbl+8)
    out_=ndi.binary_dilation(hull==0,iterations=1)
    nl,nn=ndi.label(near|out_); keep=set(np.unique(nl[out_]))-{0}
    j=(hull>0)&~np.isin(nl,list(keep))
    r_=np.where(j.any(1))[0]; yb=r_.min()+0.82*(r_.max()-r_.min()); yy=np.arange(H)[:,None]
    dist=ndi.distance_transform_edt(j)
    j&=~((yy>yb)&(dist<18)&(sat<22)&(lum<rbl-3)&(dd<80))
    j=ndi.binary_opening(j,iterations=2); lab,n=ndi.label(j); s=ndi.sum(j,lab,range(1,n+1)); j=lab==(np.argmax(s)+1)
    # neck opening: background seen through the collar (light grey, touching the top edge in the middle)
    rows=np.where(j.any(1))[0]; cols=np.where(j.any(0))[0]; t0=rows.min(); hh=rows.max()-t0; c0,c1=cols.min(),cols.max(); ww=c1-c0
    zone=np.zeros_like(j); zone[t0:t0+int(hh*.2),c0+int(ww*.25):c0+int(ww*.75)]=True
    if bl<240:   # not on a white-background sheet
        for x in range(c0+int(ww*.22),c0+int(ww*.78)):
            ys=np.where(j[t0:t0+int(hh*.22),x])[0]
            if not len(ys): continue
            y=t0+ys.min()
            while y<t0+int(hh*.22) and j[y,x] and sat[y,x]<30 and lum[y,x]>rbl[y,0]-45 and lum[y,x]<nmax:
                j[y,x]=False; y+=1
        j=ndi.binary_opening(j,iterations=1); lab,n=ndi.label(j); s_=ndi.sum(j,lab,range(1,n+1)); j=lab==(np.argmax(s_)+1)
    rows=np.where(j.any(1))[0]; wd=j.sum(1); bot=rows.max(); base=np.median(wd[bot-int(0.06*(bot-rows.min())):bot-3])
    yc=bot
    while yc>rows.min() and wd[yc]<base*1.25: yc-=1
    sp={}
    for y in range(yc+6,bot+1):
        xs=np.where(j[y])[0]
        if len(xs): sp[y]=(xs.min(),xs.max())
    ks=sorted(sp)
    for y in range(yc+6,bot+1):
        if y in sp: a_,b_=sp[y]
        else:
            up=[k for k in ks if k<y]; dn=[k for k in ks if k>y]
            if not up or not dn: continue
            a_=max(sp[up[-1]][0],sp[dn[0]][0]); b_=min(sp[up[-1]][1],sp[dn[0]][1])
        j[y,a_:b_+1]=True
    j=ndi.binary_fill_holes(cv2.morphologyEx(j.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)).astype(bool))
    dist=ndi.distance_transform_edt(j)
    sh=j&(dist<16)&(sat<20)&(lum<bl-3)&(lum>bl-110)&(np.sqrt(((p-bgc)**2).sum(2))<70)
    j=j&~sh; j=ndi.binary_opening(j,iterations=2)
    lab,n=ndi.label(j); s=ndi.sum(j,lab,range(1,n+1)); j=ndi.binary_fill_holes(lab==(np.argmax(s)+1))
    # cast shadow under cuffs and hem: grey, a bit darker than the background, at the bottom of each column run
    rows=np.where(j.any(1))[0]; ytop=rows.min()+int(0.55*(rows.max()-rows.min()))
    shd=(sat<18)&(lum<rbl-3)&(lum>rbl-100)
    for x in range(W):
        col=j[:,x]; y=H-1
        while y>=ytop:
            if col[y]:
                yb=y; y2=y
                while y2>=ytop and col[y2] and sat[y2,x]<18 and 45<lum[y2,x]<rbl[y2,0]-3 and yb-y2<40: y2-=1
                if y2>=8 and col[y2-8:y2+1].all() and (lum[y2-8:y2+1,x]<45).all():   # dark grey shadow under a black hem or cuff
                    j[y2+1:yb+1,x]=False; y=y2
                else:
                    while y>=ytop and col[y] and shd[y,x] and yb-y<40: j[y,x]=False; y-=1
                while y>=ytop and col[y]: y-=1
            y-=1
    j=ndi.binary_opening(j,iterations=1); lab,n=ndi.label(j); s=ndi.sum(j,lab,range(1,n+1)); j=ndi.binary_fill_holes(lab==(np.argmax(s)+1))
    if peel:   # dark jersey: peel light grey backdrop off the upper outline (shoulders), up to `peel` px deep
        rows=np.where(j.any(1))[0]; ytop=rows.min()+int(0.45*(rows.max()-rows.min())); up=np.zeros_like(j); up[:ytop]=True
        for _ in range(peel):
            edge=j&~ndi.binary_erosion(j)&up&(lum>150)&(sat<25)
            if not edge.any(): break
            j&=~edge
    if smooth:   # straighten the outer edge row by row: trims bits sticking out, fills notches (e.g. white trim on a white sheet)
        rows=np.where(j.any(1))[0]; t0,b0=rows.min(),rows.max()
        L=np.array([np.where(j[y])[0].min() for y in range(t0,b0+1)]); R=np.array([np.where(j[y])[0].max() for y in range(t0,b0+1)])
        Lm=ndi.median_filter(L,smooth,mode='nearest'); Rm=ndi.median_filter(R,smooth,mode='nearest')
        for i,y in enumerate(range(t0,b0+1)):
            if not (t0+0.3*(b0-t0)<y<t0+0.75*(b0-t0)): continue   # sleeve-trim zone only
            j[y,:Lm[i]]=False; j[y,Rm[i]+1:]=False
            if Lm[i]<L[i]: j[y,Lm[i]:L[i]]=True
            if Rm[i]>R[i]: j[y,R[i]+1:Rm[i]+1]=True
    return j
def bbox(m): r=np.where(m.any(1))[0]; c=np.where(m.any(0))[0]; return r.min(),r.max()+1,c.min(),c.max()+1
def segs(v,thr=0):
    r=[];st=None
    for i,x in enumerate(list(v)+[0]):
        if x>thr and st is None: st=i
        if x<=thr and st is not None: r.append([st,i]); st=None
    return r
def glyphs(panel,chars,Ht,fill,cc=False,degrey=False):
    bgc=np.median(np.concatenate([panel[:,:6].reshape(-1,3),panel[:,-6:].reshape(-1,3),panel[-6:].reshape(-1,3)]),0); d=np.sqrt(((panel-bgc)**2).sum(2)); g=d>45
    g=ndi.binary_opening(g,iterations=1)
    lab,n=ndi.label(g); sz=ndi.sum(g,lab,range(1,n+1)); keep=[]
    for i,sl in enumerate(ndi.find_objects(lab)):
        h_=sl[0].stop-sl[0].start; w_=sl[1].stop-sl[1].start
        if sz[i]>=40 and not (w_>3*h_ and w_>panel.shape[1]*0.3): keep.append(i+1)
    g=np.isin(lab,keep)
    rws=[r for r in segs(g.sum(1),2) if r[1]-r[0]>20]
    bx=[]
    if cc:
        lab2,_=ndi.label(g); cb=[]
        for sl in ndi.find_objects(lab2):
            if sl is None or sl[0].stop-sl[0].start<20: continue
            cb.append([sl[0].start,sl[0].stop,sl[1].start,sl[1].stop])
        for (t,b) in rws:
            bx+=sorted([c for c in cb if c[0]>=t-2 and c[1]<=b+2],key=lambda c:c[2])
        rws=[]
    for (t,b) in rws:
        cs=[c for c in segs(g[t:b].sum(0),0) if c[1]-c[0]>3]
        for c in cs: bx.append([t,b,c[0],c[1]])
    while len(bx)<len(chars):
        ws=[(b_[3]-b_[2])/(b_[1]-b_[0]) for b_ in bx]; i=int(np.argmax(ws)); t,b_,l,r=bx[i]
        col=g[t:b_,l:r].sum(0); lo=int((r-l)*.3); hi=int((r-l)*.7); cut=l+lo+int(np.argmin(col[lo:hi]))
        bx[i:i+1]=[[t,b_,l,cut],[t,b_,cut,r]]
    assert len(bx)==len(chars),(len(bx),chars)
    al=np.clip((d-40)/40.0,0,1)
    pieces=[];m={};x=0
    for (t,b,l,r),ch in zip(bx,chars):
        sub=g[t:b,l:r]; rr=np.where(sub.any(1))[0]; t,b=t+rr.min(),t+rr.max()+1
        t=max(t-1,0);l=max(l-1,0);b+=1;r+=1
        a=al[t:b,l:r].copy(); rgb=panel[t:b,l:r].copy()
        if cc:
            sub=g[t:b,l:r]; ll,_=ndi.label(sub); cnt=np.bincount(ll.ravel()); cnt[0]=0
            a=a*(ll==np.argmax(cnt))
        if fill:
            o=g[t:b,l:r]; ol,on=ndi.label(o)
            fills=[ndi.binary_fill_holes(ol==i) for i in range(1,on+1)]
            if fills:
                oi=int(np.argmax([f_.sum() for f_ in fills])); A=fills[oi].copy()
                for i,f_ in enumerate(fills):
                    if i!=oi and (f_&A).sum()>0.9*f_.sum(): A&=~(f_&~(ol==i+1))   # counters inside inner rings
                if degrey: A&=~((d[t:b,l:r]<28)&~o)   # leave out backdrop showing through counters
                a=np.maximum(a,ndi.gaussian_filter(A.astype(float),0.6))
        if degrey:   # grey backdrop and soft cast shadow around the glyph: not part of the lettering
            lm=rgb.mean(2); st=rgb.max(2)-rgb.min(2)
            gry=(st<25)&(lm>70)&(lm<222); gry=ndi.binary_opening(gry,iterations=1)|((st<25)&(lm>70)&(lm<200))
            a=a*~gry
        arr=np.dstack([rgb,np.clip(a,0,1)*255]).astype('uint8'); arr[arr[:,:,3]<4]=0
        gi=Image.fromarray(arr,'RGBA'); w=max(1,round(gi.width*Ht/gi.height)); gi=gi.resize((w,Ht),Image.LANCZOS)
        pieces.append((x,gi)); m[ch]=[x,w]; x+=w+2
    sp=Image.new('RGBA',(x,Ht),(0,0,0,0))
    for xx,gi in pieces: sp.paste(gi,(xx,0))
    return sp,m
def run(key):
    c=T[key]; im=np.array(Image.open(c['img']).convert('RGB')).astype(int); out='out/'+key; os.makedirs(out,exist_ok=True)
    ey0,ey1=c['ey']; ex=im[ey0:ey1,c['ex'][0]:c['ex'][1]]
    if c.get('blank')=='example':
        bl=ex.copy()
    else:
        bl=im[ey0:ey1,c['bx'][0]:c['bx'][1]].copy()
    for (x0,y0,x1,y1) in c.get('erase_blank',[]):
        X0,Y0,X1,Y1=x0-c['bx'][0],y0-ey0,x1-c['bx'][0],y1-ey0
        sub=bl[Y0:Y1,X0:X1].astype(np.uint8); bodyc=np.median(sub.reshape(-1,3),0)
        mk=(np.sqrt(((sub-bodyc)**2).sum(2))>60).astype(np.uint8); mk=cv2.dilate(mk,np.ones((5,5),np.uint8))
        bl[Y0:Y1,X0:X1]=cv2.inpaint(np.ascontiguousarray(sub[:,:,::-1]),mk,5,cv2.INPAINT_TELEA)[:,:,::-1]
    me=jmask(ex,c.get('nt',30),c.get('grow'),c.get('nmax',246),c.get('smooth',0),c.get('peel',0)); mb=jmask(bl,c.get('nt',30),c.get('grow'),c.get('nmax',246),c.get('smooth',0),c.get('peel',0)); me=fixes.apply(me,ex,c); mb=fixes.apply(mb,bl,c); eb=bbox(me); bb=bbox(mb)
    E=np.array(Image.fromarray(ex[eb[0]:eb[1],eb[2]:eb[3]].astype('uint8')).resize((bb[3]-bb[2],bb[1]-bb[0]),Image.BILINEAR)).astype(int)
    B=bl[bb[0]:bb[1],bb[2]:bb[3]]; inside=mb[bb[0]:bb[1],bb[2]:bb[3]]
    if c.get('blank')=='example':
        # decorations = cream/red marks on the green body in the name/number/sleeve-number areas
        H_,W_=B.shape[:2]
        gp=inside&(B[:,:,1]>B[:,:,0]+15)&(B[:,:,1]>B[:,:,2]); body=np.median(B[gp],0)
        dd=np.sqrt(((B-body)**2).sum(2))>38
        reg=np.zeros(dd.shape,bool); reg[int(H_*.14):int(H_*.80),int(W_*.28):int(W_*.74)]=1; reg[int(H_*.18):int(H_*.40),:int(W_*.2)]=1; reg[int(H_*.18):int(H_*.40),int(W_*.8):]=1
        # sleeve areas: only above the sleeve stripes (stripes start where a long light row appears)
        dm=dd&reg&ndi.binary_erosion(inside,iterations=4)
        lab_,n_=ndi.label(dm); sz=ndi.sum(dm,lab_,range(1,n_+1))
        for i_,z in enumerate(sz):
            sl_=ndi.find_objects(lab_)[i_]
            if (sl_[1].stop-sl_[1].start)>W_*0.3 and (sl_[0].stop-sl_[0].start)<H_*0.06: dm[lab_==i_+1]=False   # a stripe, not a number
        mk=ndi.binary_dilation(dm,iterations=4).astype(np.uint8)
        Bf=cv2.inpaint(np.ascontiguousarray(B.astype(np.uint8)[:,:,::-1]),mk,9,cv2.INPAINT_TELEA)[:,:,::-1]
        bl[bb[0]:bb[1],bb[2]:bb[3]]=Bf; B=Bf.astype(int)
    else:
        dm=(np.sqrt(((E-B)**2).sum(2))>90)&inside
    dm=ndi.binary_opening(dm,iterations=1)
    # jersey image
    a=ndi.gaussian_filter(mb.astype(float),0.8); a=np.clip((a-0.15)/0.7,0,1)
    y0,y1,x0,x1=bb[0]-1,bb[1]+1,bb[2]-1,bb[3]+1
    op=ndi.binary_erosion(a>0.9,iterations=3); idx=ndi.distance_transform_edt(~op,return_distances=False,return_indices=True); pp=bl[idx[0],idx[1]]
    rgba=np.dstack([pp,a*255]).astype('uint8')[y0:y1,x0:x1]
    pad=max(0,int(np.ceil((x1-x0)*122/117-(y1-y0))))
    if pad:
        rgba=np.pad(rgba,((pad//2,pad-pad//2),(0,0),(0,0))); y0-=pad//2; y1+=pad-pad//2
    j=Image.fromarray(rgba,'RGBA'); j=j.resize((round(j.width*JH/j.height),JH),Image.LANCZOS); j.save(out+'/j.webp','WEBP',quality=72,method=6)
    k=122/(y1-y0); iw=(x1-x0)*k; ix=(120-iw)/2
    V=lambda x,y:(ix+(x+bb[2]-x0)*k,(y+bb[0]-y0)*k)
    lab,n=ndi.label(ndi.binary_dilation(dm,iterations=3)); comps=[]
    for i,sl in enumerate(ndi.find_objects(lab)):
        cnt=(dm[sl]&(lab[sl]==i+1)).sum()
        if cnt<120: continue
        (ax,ay),(bx_,by)=V(sl[1].start+3,sl[0].start+3),V(sl[1].stop-3,sl[0].stop-3)
        comps.append([ax,ay,bx_,by,int(cnt)])
    Image.fromarray((dm*255).astype('uint8')).save(out+'/diff.png')
    gy0,gy1=c['gy']
    ds,md=glyphs(im[gy0:gy1,c['dx'][0]:c['dx'][1]],'0123456789',72,c.get('fill'),c.get('cc'),c.get('degrey'))
    ls,ml=glyphs(im[gy0:gy1,c['lx'][0]:c['lx'][1]],'ABCDEFGHIJKLMNOPQRSTUVWXYZ',44,c.get('fill'),c.get('cc'),c.get('degrey'))
    Ix,Iw=ml['I']; ml['-']=[Ix,Iw,15,0.47,0.61]; ml["'"]=[Ix,Iw,6,0.04,0.3]; ml['’']=ml["'"]
    if c.get('sleeve_fill'):   # sleeve numbers drawn in another colour than the back number
        A=np.array(ds).astype(int); op=A[:,:,3]>200; fc=np.median(A[op][:,:3],0)
        near=np.sqrt(((A[:,:,:3]-fc)**2).sum(2))<110; tc=np.array([int(c['sleeve_fill'][i:i+2],16) for i in (1,3,5)])
        A[near,:3]=tc; Image.fromarray(A.astype('uint8'),'RGBA').save(out+'/s.webp','WEBP',quality=62,method=6)
    elif os.path.exists(out+'/s.webp'): os.remove(out+'/s.webp')
    ds.save(out+'/d.webp','WEBP',quality=62,method=6); ls.save(out+'/l.webp','WEBP',quality=62,method=6)
    json.dump({'k':k,'ox':int(bb[2]-x0),'oy':int(bb[0]-y0),'ix':round(ix,2),'iw':round(iw,2),'comps':comps,'md':md,'ml':ml,'dW':ds.width,'lW':ls.width},open(out+'/geo.json','w'))
    print(key,'ix',round(ix,2),'iw',round(iw,2),'comps',len(comps),[os.path.getsize(out+'/'+f) for f in ('j.webp','d.webp','l.webp')])
for key in (sys.argv[1:] or T): run(key)
