# Writes nhl_j2.js: the J2 / J2G entries the site needs (pasted into index.html between the NHL JERSEYS markers)
import json,sys,hashlib
H=lambda f:hashlib.md5(open(f,'rb').read()).hexdigest()[:6]
from PIL import Image
sys.path.insert(0,'.'); from cfg import T
import numpy as np
def kerns(path,m,chars,gap,target):
    # pair kerning from the glyph ink: move each pair so the closest ink (rows within 2 px) is `target` px apart
    A=np.array(Image.open(path).convert('RGBA'))[:,:,3]>100; H=A.shape[0]; P={}
    for ch in chars:
        x,w=m[ch][:2]; g=A[:,x:x+w]; le=np.full(H,np.nan); re_=np.full(H,np.nan)
        for y in range(H):
            xs=np.where(g[y])[0]
            if len(xs): le[y]=xs[0]; re_[y]=xs[-1]
        P[ch]=(w,le,re_)
    kp={}
    for a in chars:
        for b in chars:
            wa,_,ra=P[a]; _,lb,_=P[b]; best=None
            for dy in (-2,-1,0,1,2):
                lb2=np.roll(lb,dy); v=(wa+gap+lb2)-ra-1
                if dy>0: v[:dy]=np.nan
                if dy<0: v[dy:]=np.nan
                if np.isfinite(v).any():
                    mn=np.nanmin(v); best=mn if best is None else min(best,mn)
            if best is not None:
                k=int(round(max(-10,min(10,target-best))))
                if k: kp[a+b]=k
    return kp
P=json.load(open('P.json')); J2={}; G2={}
for k,c in T.items():
    G=json.load(open(f'out/{k}/geo.json')); kl=k.lower()
    p=dict(P[k])
    for kk in ('nm','nu','sl'): p[kk]=[round(float(v),3) for v in p[kk]]
    p['ix'],p['iw']=float(p['ix']),float(p['iw'])
    J2[c['name']]={'v2':1,'p':p,'img':f'jerseys/nhl/nhl_{kl}.webp?v='+H(f'out/{k}/j.webp')}
    d=Image.open(f'out/{k}/d.webp'); l=Image.open(f'out/{k}/l.webp')
    G2['nhl'+kl+'d']={'src':f'jerseys/nhl/nhl_{kl}d.webp?v='+H(f'out/{k}/d.webp'),'W':d.width,'H':d.height,'m':G['md']}
    import os
    if os.path.exists(f'out/{k}/s.webp'):
        p['s']='nhl'+kl+'s'; G2['nhl'+kl+'s']={'src':f'jerseys/nhl/nhl_{kl}s.webp?v='+H(f'out/{k}/s.webp'),'W':d.width,'H':d.height,'m':G['md']}
    G2['nhl'+kl+'l']={'hy':2,'k':{},'src':f'jerseys/nhl/nhl_{kl}l.webp?v='+H(f'out/{k}/l.webp'),'W':l.width,'H':l.height,'m':G['ml']}
    if c.get('kern') is not None:   # italic sheets: even out the letter and number spacing pair by pair
        G2['nhl'+kl+'l']['kp']=kerns(f'out/{k}/l.webp',G['ml'],'ABCDEFGHIJKLMNOPQRSTUVWXYZ',c.get('gl',3),c['kern'])
        G2['nhl'+kl+'d']['kp']=kerns(f'out/{k}/d.webp',G['md'],'0123456789',c.get('gd',4),c['kern'])
js='/* NHL JERSEYS (built by jerseys/nhl/build_js.py from the templates in jerseys/nhl) */\nObject.assign(J2G, '+json.dumps(G2,ensure_ascii=False,separators=(',',':'))+');\nObject.assign(J2, '+json.dumps(J2,ensure_ascii=False,separators=(',',':'))+');\n/* END NHL JERSEYS */\n'
open('nhl_j2.js','w').write(js); print('nhl_j2.js',len(js),'teams',len(J2))
