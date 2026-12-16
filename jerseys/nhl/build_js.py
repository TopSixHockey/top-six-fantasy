# Writes nhl_j2.js: the J2 / J2G entries the site needs (pasted into index.html between the NHL JERSEYS markers)
import json,sys,hashlib
H=lambda f:hashlib.md5(open(f,'rb').read()).hexdigest()[:6]
from PIL import Image
sys.path.insert(0,'.'); from cfg import T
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
js='/* NHL JERSEYS (built by jerseys/nhl/build_js.py from the templates in jerseys/nhl) */\nObject.assign(J2G, '+json.dumps(G2,ensure_ascii=False,separators=(',',':'))+');\nObject.assign(J2, '+json.dumps(J2,ensure_ascii=False,separators=(',',':'))+');\n/* END NHL JERSEYS */\n'
open('nhl_j2.js','w').write(js); print('nhl_j2.js',len(js),'teams',len(J2))
