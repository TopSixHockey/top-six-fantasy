import json,sys,numpy as np
from PIL import Image
from scipy import ndimage as ndi
sys.path.insert(0,'.'); from cfg import T
def runs(v,minv):
    r=[];st=None
    for i,x in enumerate(list(v)+[0]):
        if x>=minv and st is None: st=i
        if x<minv and st is not None: r.append((st,i)); st=None
    return r
P={}
for k,c in T.items():
    G=json.load(open(f'out/{k}/geo.json')); dm=np.array(Image.open(f'out/{k}/diff.png'))>0; K=G['k']
    X=lambda x:G['ix']+(x+G['ox'])*K; Y=lambda y:(y+G['oy'])*K
    H,W=dm.shape; xs=np.arange(W); xv=G['ix']+(xs+G['ox'])*K
    band=(xv>33)&(xv<87)
    prof=dm[:,band].sum(1)
    rr=[(a,b) for a,b in runs(prof,2) if (b-a)*K>5 and Y(a)>10]
    # drop thin stripe-like rows at the top of a run (rows where nearly the whole band is set)
    def tight(a,b):
        sub=dm[a:b][:,band]; cols=np.where(sub.any(0))[0]; full=sub.mean(1)>0.85
        while a<b and full[0]: a+=1; full=full[1:]
        return a,b
    rr=[tight(a,b) for a,b in rr]
    # name: first run 7-17 units tall; number: next run >25 tall. If merged, split at weakest row
    if (rr[0][1]-rr[0][0])*K>30:
        a,b=rr[0]; seg=prof[a:b]; lo=int(6/K); hi=int(20/K); cut=a+lo+int(np.argmin(seg[lo:hi])); rr=[(a,cut),(cut+1,b)]+rr[1:]
    (na,nb_),(ua,ub_)=rr[0],rr[1]
    def xr(a,b):
        sub=dm[a:b]; cols=np.where(sub[:,band].any(0))[0]; xi=np.where(band)[0][cols]; return X(xi.min()),X(xi.max()+1)
    nx0,nx1=xr(na,nb_); ux0,ux1=xr(ua,ub_)
    nb=[nx0,Y(na),nx1,Y(nb_)]; ub=[ux0,Y(ua),ux1,Y(ub_)]
    if c.get('nmo'): nb=c['nmo']   # name box measured by hand (e.g. letters on a nameplate)
    if c.get('nuo'): ub=c['nuo']
    # sleeves: comps outside the body
    cs=[a for a in G['comps'] if a[4]>150]
    cx=lambda a:(a[0]+a[2])/2; cy=lambda a:(a[1]+a[3])/2; h=lambda a:a[3]-a[1]
    sl=[a for a in cs if (cx(a)<30 or cx(a)>90) and 15<cy(a)<50 and 8<h(a)<22 and 3<(a[2]-a[0])<22]
    def U(bs): return [min(b[0] for b in bs),min(b[1] for b in bs),max(b[2] for b in bs),max(b[3] for b in bs)]
    if c.get('slo'): L,R=c['slo']   # sleeve number boxes measured by hand [x0,y0,x1,y1] in viewBox units
    else: L=U([a for a in sl if cx(a)<60]); R=U([a for a in sl if cx(a)>60])
    md,ml=G['md'],G['ml']
    nmw=sum(ml[ch][1] for ch in c['nm']); gl=c.get('gl',3); f=(nb[3]-nb[1])/44
    nsx=(nb[2]-nb[0])/((nmw+gl*(len(c['nm'])-1))*f)
    nuw=sum(md[ch][1] for ch in c['num']); gd=c.get('gd',4); fd=(ub[3]-ub[1])/72
    usx=(ub[2]-ub[0])/((nuw+gd*(len(c['num'])-1))*fd)
    sh=((L[3]-L[1])+(R[3]-R[1]))/2; st=(L[1]+R[1])/2; fs=sh/72
    ssx=(L[2]-L[0])/(((nuw+3*(len(c['num'])-1)) if c.get('sf') else md[c['num'][0]][1])*fs)
    if c.get('slo'): ssx=(R[2]-R[0])/(md[c['num'][-1]][1]*fs)
    if c.get('ssx'): ssx=c['ssx']
    p={'d':'nhl'+k.lower()+'d','l':'nhl'+k.lower()+'l','ix':G['ix'],'iw':G['iw'],
       'nm':[round((nb[0]+nb[2])/2,2),round(nb[1],2),round(nb[3]-nb[1],2),round(nsx,3),gl,70],
       'nu':[round((ub[0]+ub[2])/2,2),round(ub[1],2),round(ub[3]-ub[1],2),round(usx,3),gd],
       'sl':[round(cx(L),2),round(cx(R),2),round(st,2),round(sh,2),round(ssx,3)]}
    if c.get('nmdy'): p['nm'][1]=round(p['nm'][1]+c['nmdy'],2)   # move the name up (negative) or down, viewBox units
    if c.get('nus'):   # scale the back number about its centre
        h0=p['nu'][2]; p['nu'][2]=round(h0*c['nus'],2); p['nu'][1]=round(p['nu'][1]-(p['nu'][2]-h0)/2,2)
    if c.get('nudy'): p['nu'][1]=round(p['nu'][1]+c['nudy'],2)   # move the back number up (negative) or down
    if c.get('nms'):   # scale the name about its centre
        h0=p['nm'][2]; p['nm'][2]=round(h0*c['nms'],2); p['nm'][1]=round(p['nm'][1]-(p['nm'][2]-h0)/2,2)
    if c.get('nk'): p['nk']=c['nk']   # skew the back number (degrees; positive straightens a right lean)
    if c.get('nmdx'): p['nm'][0]=round(p['nm'][0]+c['nmdx'],2)   # move the name right (positive) or left
    if c.get('sf'): p['sf']=3
    if c.get('np'): p['np']=c['np']
    if c.get('sk'): p['sk']=c['sk']   # sleeve numbers: skew in degrees, or 'r<deg>' to rotate (e.g. shoulder numbers)   # nameplate [colour, side padding, top, height]
    P[k]=p; print(k,p['nm'],p['nu'],p['sl'])
json.dump(P,open('P.json','w'))
