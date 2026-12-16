import numpy as np, cv2
from scipy import ndimage as ndi
def hemfix(j,p,fill=True):
    """Straight hem sides: fill the hem (stripes and red) out to its vertical sides."""
    H,W=j.shape; cx=W//2; sat=p.max(2)-p.min(2); lum=p.mean(2)
    rows=np.where(j.any(1))[0]; t0,b0=rows.min(),rows.max()
    def run(y):
        r=j[y]
        if not r[cx]: return None
        l=cx; rr=cx
        while l>0 and r[l-1]: l-=1
        while rr<W-1 and r[rr+1]: rr+=1
        return l,rr
    hr=[(y,run(y)) for y in range(t0+int(0.7*(b0-t0)),b0+1)]
    hr=[(y,r) for y,r in hr if r and r[0]>0.1*W]
    if not hr: return j
    hL=int(np.median([r[0] for y,r in hr])); hR=int(np.median([r[1] for y,r in hr])); y0=hr[0][0]
    for y in range(max(t0,y0-60),b0+1):   # light backdrop wedged between a cuff and the hem
        for xs in (slice(0,max(hL,0)),slice(hR+1,W)):
            j[y,xs]&=~((lum[y,xs]>60)&(sat[y,xs]<40))
    for y in range(y0,b0+1):
        r=run(y)
        if r:   # trim anything of the hem sticking out past its sides
            if r[0]<hL-1: j[y,r[0]:hL-1]=False
            if r[1]>hR+1: j[y,hR+2:r[1]+1]=False
        if not fill: continue
        seg=slice(hL,hR+1)
        j[y,seg]|=(sat[y,seg]>60)|(lum[y,seg]<90)|((lum[y,seg]>225)&(sat[y,seg]<20)&j[y,cx]&(lum[y,cx]>225)&(y<y0+0.5*(b0-y0)))
    return j
def neckfix(j,p,pad=30):
    """Collar: fill the white collar between the piping on top and the shoulders below."""
    H,W=j.shape; rows=np.where(j.any(1))[0]; t0,b0=rows.min(),rows.max(); zt=t0+int(0.14*(b0-t0))
    top=np.zeros_like(j); top[t0:zt]=j[t0:zt]
    pz=top.copy(); pz[t0+int(0.06*(b0-t0)):]=False
    blue=pz&(p[:,:,2]>p[:,:,0]+40)   # the coloured piping on top of the collar
    cols=np.where(blue.any(0))[0] if blue.sum()>50 else np.where(top[:t0+int(0.03*(b0-t0))].any(0))[0]
    if not len(cols): return j
    x0=max(cols.min()-pad,0); x1=min(cols.max()+pad,W-1)
    sub=top.copy(); sub[:, :x0]=False; sub[:, x1+1:]=False
    for x in range(cols.min(),cols.max()+1):   # leave out the piping itself, so the hull's top is the piping's lower edge
        ys=np.where(sub[:,x])[0]
        if len(ys):
            y=ys[0]
            while y<zt and sub[y,x]: sub[y,x]=False; y+=1
            if y<zt: sub[y,x]=True   # keep the lower edge point
    cs,_=cv2.findContours(sub.astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    hull=np.zeros_like(j,np.uint8); cv2.fillPoly(hull,[cv2.convexHull(np.vstack(cs))],1)
    hull[:, :x0]=0; hull[:, x1+1:]=0; hull[zt:]=0
    def first(x):
        ys=np.where(j[:zt,x])[0]; return ys[0] if len(ys) else None
    side_fill=[]
    for side in (0,1):   # beside the piping: collar edge runs straight from the piping tip down to the shoulder
        xt=cols.min() if side==0 else cols.max(); xs_=max(xt-pad,0) if side==0 else min(xt+pad,W-1)
        yt=first(xt); ys_=first(xs_)
        if yt is None or ys_ is None: continue
        rng=range(xs_,xt) if side==0 else range(xt+1,xs_+1)
        for x in rng:
            yl=int(round(yt+(ys_-yt)*(x-xt)/(xs_-xt))); f=first(x)
            if f is not None and f>yl: side_fill.append((x,yl,f))
        if side==0: hull[:, :xt]=0
        else: hull[:, xt+1:]=0
    for x in range(cols.min(),cols.max()+1):   # nothing above the piping (that is the neck opening)
        ys=np.where(top[:,x])[0]
        if len(ys):
            y=ys[0]
            while y+1<zt and top[y+1,x]: y+=1
            hull[:y+1,x]=0
    j=j|(hull>0)
    for x,yl,f in side_fill: j[yl:f,x]=True
    return j

def tidy(j,n=2):
    """Round off one-pixel steps on the outline."""
    j=ndi.binary_closing(j,iterations=n); j=ndi.binary_opening(j,iterations=n)
    lab,k=ndi.label(j); sz=ndi.sum(j,lab,range(1,k+1)); return ndi.binary_fill_holes(lab==(np.argmax(sz)+1))

def edgeinterp(j,p,maxrun=0.15,tol=6):
    """Light stripes on the sleeves: draw the outer edge straight across them, from the dark rows above and below."""
    H,W=j.shape; lum=p.mean(2); sat=p.max(2)-p.min(2)
    rows=np.where(j.any(1))[0]; t0,b0=rows.min(),rows.max(); hh=b0-t0
    ys=np.arange(t0+int(0.25*hh),t0+int(0.92*hh))
    for side in (0,1):
        E=np.array([ (np.where(j[y])[0].min() if side==0 else np.where(j[y])[0].max()) for y in ys])
        inn=np.clip(E+(3 if side==0 else -3),0,W-1)
        light=np.array([lum[y,x]>165 and sat[y,x]<40 for y,x in zip(ys,inn)])
        i=0
        while i<len(ys):
            if not light[i]: i+=1; continue
            k=i
            while k<len(ys) and light[k]: k+=1
            if i>0 and k<len(ys) and (k-i)<maxrun*hh and abs(E[i-1]-E[k])<=tol:
                for q in range(i,k):
                    y=ys[q]; e=int(round(E[i-1]+(E[k]-E[i-1])*(q-i+1)/(k-i+1)))
                    if side==0:
                        j[y,:e]=False; j[y,e:E[q]]=True
                    else:
                        j[y,e+1:]=False; j[y,E[q]+1:e+1]=True
            i=k
    return j

def apply(j,p,c):
    for f in c.get('fix',[]):
        if f=='edge': j=edgeinterp(j,p)
        elif f=='hem': j=hemfix(j,p)
        elif f=='hemtrim': j=hemfix(j,p,fill=False)
        elif f=='neck': j=neckfix(j,p)
        elif f=='neckclean': j=neckclean(j,p)
        elif f=='necksmooth': j=necksmooth(j,p)
        elif f=='hemext': j=hemext(j,p)
        elif f=='edgefit': j=edgefit(j,p)
        elif f=='hemfit': j=hemfit(j,p)
        elif f=='shadow': j=shadow(j,p)
    return tidy(j,2) if c.get('fix') else j

def neckclean(j,p,pad=27,tipband=10):
    """Collar on a light sheet (grey/white collar): keep the collar under its coloured piping, drop the backdrop
    inside the piping's U and beside the collar."""
    H,W=j.shape; sat=p.max(2)-p.min(2)
    rows=np.where(j.any(1))[0]; t0,b0=rows.min(),rows.max(); zt=t0+int(0.14*(b0-t0))
    col=(sat>60)&j
    tb=np.full(W,10**6)
    for x in range(W):
        ys=np.where(col[t0:zt,x])[0]
        if len(ys): tb[x]=t0+ys[0]
    ytop=tb.min(); pc=np.where(tb<=ytop+tipband)[0]
    if not len(pc): return j
    xa,xb=pc.min(),pc.max()
    for x in range(xa,xb+1):   # inside the U: nothing above the piping
        if tb[x]<10**6: j[:tb[x],x]=False
    for side in (0,1):
        xt=xa if side==0 else xb; xs=xt-pad if side==0 else xt+pad
        if xs<0 or xs>=W or tb[xs]==10**6: continue
        yt=tb[xt]; ys=tb[xs]
        for x in (range(xs,xt) if side==0 else range(xt+1,xs+1)):
            yl=int(round(yt+(ys-yt)*(x-xt)/(xs-xt))); j[:max(yl,0),x]=False
            if tb[x]<10**6 and tb[x]>yl: j[yl:tb[x],x]=True   # the collar runs straight from the tip to the shoulder
        rng=range(0,xs) if side==0 else range(xs+1,W)
        for x in rng:   # past the shoulder point: nothing grey above the coloured shoulder
            if tb[x]<10**6: j[:tb[x],x]&=~(sat[:tb[x],x]<40)
    return j

def necksmooth(j,p,win=15):
    """Smooth the top edge of the collar: fills nicks left where a seam crosses the collar."""
    H,W=j.shape; rows=np.where(j.any(1))[0]; t0,b0=rows.min(),rows.max(); zt=t0+int(0.14*(b0-t0))
    cols=np.where(j.any(0))[0]; c0,c1=cols.min(),cols.max(); xa=c0+int(0.2*(c1-c0)); xb=c0+int(0.8*(c1-c0))
    xs=np.arange(xa,xb+1); top=np.array([np.where(j[:,x])[0][0] for x in xs])
    sm=ndi.median_filter(top,win,mode='nearest')
    for x,a,b in zip(xs,top,sm):
        if b<zt:
            j[:b,x]=False
            if b<a: j[b:a,x]=True
    return j

def hemext(j,p,maxrows=90,dark=150):
    """White hem on a light sheet: carry the body down over the hem until the dark cast shadow below it."""
    H,W=j.shape; lum=p.mean(2); cx=W//2
    rows=np.where(j[:,cx])[0]; yb=rows.max()
    r=j[yb-6]; l=cx; rr=cx
    while l>0 and r[l-1]: l-=1
    while rr<W-1 and r[rr+1]: rr+=1
    xs=list(range(l,rr+1)); st=[]
    for x in xs:   # first dark pixel below the hem, a few rows down at least (seams are dark too)
        y=yb+8
        while y<min(H,yb+maxrows) and lum[y,x]>=dark: y+=1
        st.append(y)
    st=ndi.median_filter(np.array(st),31,mode='nearest')
    for x,y in zip(xs,st):
        if y<min(H,yb+maxrows): j[yb:y,x]=True
    return j

def edgefit(j,p,fitrows=80):
    """Light (white) lower sleeves on a light sheet: draw the outer sleeve edge as a straight line carried on
    from the coloured part of the sleeve above, down to the cuff."""
    H,W=j.shape; sat=p.max(2)-p.min(2)
    rows=np.where(j.any(1))[0]; t0,b0=rows.min(),rows.max(); hh=b0-t0
    for side in (0,1):
        ys=[];E=[];rel=[]
        for y in range(t0+int(0.3*hh),b0+1):
            xs=np.where(j[y])[0]
            if not len(xs): continue
            e=xs[0] if side==0 else xs[-1]; xi=min(max(e+(4 if side==0 else -4),0),W-1)
            ys.append(y); E.append(e); rel.append(sat[y,xi]>40)
        ys=np.array(ys); E=np.array(E,float); rel=np.array(rel)
        if rel.sum()<20: continue
        last=np.where(rel)[0][-1]
        idx=np.where(rel[:last+1])[0][-fitrows:]
        a,b=np.polyfit(ys[idx],E[idx],1)
        # the sleeve's lowest row: where the outer run ends (the cuff)
        lum=p.mean(2); found=[]
        for i in range(last+1,len(ys)):   # the white sleeve's own edge: walk out from inside while the cloth stays bright
            y=ys[i]; e0=int(round(a*y+b))
            if abs(e0-E[i])>25: break   # past the cuff: the outline jumps to the hem
            x=e0+(15 if side==0 else -15); st=-1 if side==0 else 1
            while 0<x<W-1 and lum[y,x+st]>228: x+=st
            found.append((i,x))
        if found:   # straight taper from the last coloured row to where the white cloth ends at the cuff
            ex=np.array([f[1] for f in found],float); n=len(ex); eb=np.median(ex[int(n*0.6):int(n*0.9)+1])
            yb_=ys[found[int(n*0.75)][0]]; y0_=ys[last]; e0_=E[last]
            found=[(i,int(round(e0_+(eb-e0_)*(ys[i]-y0_)/max(yb_-y0_,1)))) for i,_ in found]
        for i,e in found:
            y=ys[i]
            if side==0: j[y,:e]=False; j[y,e:int(E[i])]=True
            else: j[y,e+1:]=False; j[y,int(E[i])+1:e+1]=True
        for i in range(0,last):   # light stripes in between: straight across
            if not rel[i]:
                k=i
                while k<last and not rel[k]: k+=1
                if i>0:
                    for q in range(i,k):
                        e=int(round(E[i-1]+(E[k]-E[i-1])*(q-i+1)/(k-i+1))); y=ys[q]
                        if side==0: j[y,:e]=False; j[y,e:int(E[q])]=True
                        else: j[y,e+1:]=False; j[y,int(E[q])+1:e+1]=True
    return j

def hemfit(j,p,corner=10):
    """White hem: straight sides, carried down from the coloured stripes just above it."""
    H,W=j.shape; sat=p.max(2)-p.min(2); cx=W//2
    rows=np.where(j[:,cx])[0]; t0,b0=rows.min(),rows.max()
    def run(y):
        r=j[y]; l=cx; rr=cx
        if not r[cx]: return None
        while l>0 and r[l-1]: l-=1
        while rr<W-1 and r[rr+1]: rr+=1
        return l,rr
    hr=[(y,run(y)) for y in range(t0+int(0.7*(b0-t0)),b0+1)]
    hr=[(y,r) for y,r in hr if r and r[0]>0.1*W]
    if not hr: return j
    col=[(y,r) for y,r in hr if sat[y,r[0]+4]>40 and sat[y,r[1]-4]>40]
    if len(col)<5: return j
    hL=int(np.median([r[0] for y,r in col])); hR=int(np.median([r[1] for y,r in col]))
    for y,r in hr:
        if y>b0-corner or (sat[y,r[0]+4]>40 and sat[y,r[1]-4]>40): continue
        j[y,r[0]:hL]=False; j[y,hR+1:r[1]+1]=False; j[y,hL:hR+1]=True
    return j

def shadow(j,p,maxrun=45):
    """Dark grey cast shadow right under coloured or white cloth (cuffs, hem): strip it off the bottom of each column."""
    H,W=j.shape; lum=p.mean(2); sat=p.max(2)-p.min(2)
    rows=np.where(j.any(1))[0]; ytop=rows.min()+int(0.55*(rows.max()-rows.min()))
    for x in range(W):
        col=j[:,x]; y=H-1
        while y>=ytop:
            if col[y]:
                yb=y; y2=y
                while y2>=ytop and col[y2] and sat[y2,x]<25 and 20<lum[y2,x]<225 and yb-y2<maxrun: y2-=1
                if y2<yb and col[y2] and (sat[y2,x]>=25 or lum[y2,x]>=225 or lum[y2,x]<=20): j[y2+1:yb+1,x]=False
                y=y2
                while y>=ytop and col[y]: y-=1
            y-=1
    return j
