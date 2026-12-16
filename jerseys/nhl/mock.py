import json,sys,numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0,'.'); from cfg import T
P=json.load(open('P.json')); K=4
def gl(can,sheet,mp,H,s,cx,top,hgt,sx,gap,maxw=None):
    f=hgt/H; gs=[mp[ch] for ch in s if ch in mp]; c=0;pos=[]
    for j,g in enumerate(gs):
        if j: c+=gap
        pos.append(c); c+=(g[2] if len(g)>2 else g[1])
    fx=f*sx
    if maxw and c*fx>maxw: fx=maxw/c
    x0=cx-c*fx/2
    for g,p in zip(gs,pos):
        cr=sheet.crop((g[0],0,g[0]+g[1],H)).resize((max(1,round(g[1]*fx*K)),round(hgt*K)),Image.LANCZOS)
        can.alpha_composite(cr,(round((x0+p*fx)*K),round(top*K)))
tiles=[]
for k in (sys.argv[1:] or T):
    c=T[k]; p=P[k]; G=json.load(open(f'out/{k}/geo.json'))
    can=Image.new('RGBA',(120*K,122*K),(235,235,235,255))
    J=Image.open(f'out/{k}/j.webp').convert('RGBA').resize((round(p['iw']*K),122*K),Image.LANCZOS); can.alpha_composite(J,(round(p['ix']*K),0))
    D=Image.open(f'out/{k}/d.webp').convert('RGBA'); L=Image.open(f'out/{k}/l.webp').convert('RGBA')
    if p.get('np'):
        col,pad,top,hh=p['np']; f=p['nm'][2]/44; w=(sum(G['ml'][ch][1] for ch in c['nm'])+p['nm'][4]*(len(c['nm'])-1))*f*p['nm'][3]
        ImageDraw.Draw(can).rectangle([(p['nm'][0]-w/2-pad)*K,top*K,(p['nm'][0]+w/2+pad)*K,(top+hh)*K],fill=col)
    gl(can,L,G['ml'],44,c['nm'],*p['nm'])
    gl(can,D,G['md'],72,c['num'],*p['nu'])
    sl=p['sl']; ds=c['num']
    import os
    if os.path.exists(f'out/{k}/s.webp'): D=Image.open(f'out/{k}/s.webp').convert('RGBA')
    if p.get('sf'):
        gl(can,D,G['md'],72,ds,sl[0],sl[2],sl[3],sl[4],3); gl(can,D,G['md'],72,ds,sl[1],sl[2],sl[3],sl[4],3)
    elif p.get('sk') and str(p['sk'][0]).startswith('r'):
        for ch,cxs,ang in ((ds[0],sl[0],p['sk'][0]),(ds[-1],sl[1],p['sk'][1])):
            lay=Image.new('RGBA',can.size,(0,0,0,0)); gl(lay,D,G['md'],72,ch,cxs,sl[2],sl[3],sl[4],0)
            lay=lay.rotate(-float(ang[1:]),center=(cxs*K,(sl[2]+sl[3]/2)*K),resample=Image.BICUBIC); can.alpha_composite(lay)
    else:
        gl(can,D,G['md'],72,ds[0],sl[0],sl[2],sl[3],sl[4],0); gl(can,D,G['md'],72,ds[-1],sl[1],sl[2],sl[3],sl[4],0)
    im=Image.open(c['img']).convert('RGB'); ex=im.crop((c['ex'][0],c['ey'][0],c['ex'][1],c['ey'][1])).resize((120*K,round(120*K*(c['ey'][1]-c['ey'][0])/(c['ex'][1]-c['ex'][0]))))
    t=Image.new('RGB',(240*K+8,122*K),'white'); t.paste(can.convert('RGB'),(0,0)); t.paste(ex,(120*K+8,0)); ImageDraw.Draw(t).text((4,4),k,fill='blue')
    tiles.append(t.resize((t.width//2,t.height//2)))
W=Image.new('RGB',(3*tiles[0].width+10,((len(tiles)+2)//3)*tiles[0].height),'white')
for i,t in enumerate(tiles): W.paste(t,((i%3)*(t.width+5),(i//3)*t.height))
W.save('mock.jpg',quality=72); print(W.size)
