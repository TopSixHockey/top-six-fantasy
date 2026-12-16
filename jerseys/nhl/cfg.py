# NHL jersey templates: one entry per team (template file, example name/number, crop boxes)
import os
U=os.path.dirname(os.path.abspath(__file__))+'/'
S=dict(ey=(60,732),ex=(4,622),bx=(632,1250),gy=(800,1250),dx=(4,622),lx=(632,1250))
def s(img,nm,num,**k):
    d=dict(S); d.update(img=U+img+'.png',nm=nm,num=num); d.update(k); return d
T={
 'ANA':s('tpl_ana','CARLSSON','91',name='Anaheim Ducks',fill=1,degrey=1),
 'BOS':s('tpl_bos','HAGENS','44',name='Boston Bruins',ey=(66,705),gy=(785,1248),dx=(632,1250),lx=(4,622),grow=1,smooth=41,peel=8),
 'CHI':s('tpl_chi','FRONDELL','16',name='Chicago Blackhawks',nmdy=-2,nudy=-1.5),
 'BUF':s('tpl_buf','THOMPSON','72',name='Buffalo Sabres',ey=(66,705),gy=(785,1248),dx=(632,1250),lx=(4,622)),
 'CBJ':s('tpl_cbj','FANTILLI','19',name='Columbus Blue Jackets',ey=(66,705),gy=(785,1248),dx=(632,1250),lx=(4,622)),
 'COL':s('tpl_col','LANDESKOG','92',name='Colorado Avalanche',ey=(66,705),gy=(785,1248),dx=(632,1250),lx=(4,622),slo=[[13.8,29.3,22.4,45.1],[97.8,29.3,106.4,45.1]],nmax=160,fix=['neckclean']),
 'DAL':s('tpl_dal','RANTANEN','96',name='Dallas Stars',ey=(66,705),gy=(785,1248),dx=(632,1250),lx=(4,622)),
 'DET':s('tpl_det','RAYMOND','23',name='Detroit Red Wings',fix=['shadow','hemext']),
 'CGY':s('tpl_cgy','FARABEE','86',name='Calgary Flames',nmdy=-2,nudy=-1.5,ey=(66,705),gy=(785,1248),dx=(632,1250),lx=(4,622)),
 'EDM':s('tpl_edm','MCDAVID','97',name='Edmonton Oilers'),
 'CAR':s('tpl_car','AHO','20',name='Carolina Hurricanes',nmdy=-2,ey=(66,705),gy=(785,1248),dx=(632,1250),lx=(4,622),nmax=256,fix=['edge']),
 'MIN':s('tpl_min','BOLDY','12',name='Minnesota Wild',blank='example',nudy=3),
 'LAK':s('tpl_lak','KEMPE','9',name='Los Angeles Kings',smooth=201,fix=['edge','hemtrim']),
 'FLA':s('tpl_fla','BARKOV','16',name='Florida Panthers',nus=1.1,nudy=2,ey=(66,705),gy=(785,1248),dx=(632,1250),lx=(4,622),slo=[[30.9,2.55,37.0,15.55],[83.3,2.4,89.4,15.4]],sk=['r70','r-70'],ssx=1.0),
 'MTL':s('tpl_mtl','SUZUKI','14',name='Montréal Canadiens',ey=(15,725),ex=(10,682),bx=(692,1368),gy=(800,1030),dx=(20,680),lx=(715,1365),fill=1,nt=3,nudy=-2,smooth=41,fix=['edge','hem','neck'],nms=1.1),
 'NSH':s('tpl_nsh','STAMKOS','91',name='Nashville Predators',ey=(66,705),gy=(785,1248),dx=(632,1250),lx=(4,622),cc=1,gl=-8,gd=-12,nk=16,nmdx=1.5,kern=1),
 'NJD':s('tpl_njd','HUGHES','86',name='New Jersey Devils',ey=(64,705),gy=(775,1248),dx=(632,1250),lx=(4,622),fix=['shadow']),
 'NYI':s('tpl_nyi','BARZAL','13',name='New York Islanders',ey=(66,705),gy=(785,1248),dx=(632,1250),lx=(4,622),fix=['edgefit','hemfit']),
 'NYR':s('tpl_nyr','ZIBANEJAD','93',name='New York Rangers',ey=(66,705),gy=(785,1248),dx=(632,1250),lx=(4,622),fix=['shadow','hemfit']),
 'OTT':s('tpl_ott','STUTZLE','18',name='Ottawa Senators',ey=(66,705),gy=(785,1248),dx=(632,1250),lx=(4,622),slo=[[13.6,45.8,19.4,59.3],[100.0,45.6,108.6,59.3]]),
 'PHI':s('tpl_phi','MICHKOV','39',name='Philadelphia Flyers',ey=(66,705),gy=(785,1248),dx=(632,1250),lx=(4,622),nmo=[38.3,28.6,83.1,40.3],nuo=[32.9,45.4,88.1,93.4],np=['#f4f4f4',3.1,27.3,15.1],sleeve_fill='#141414'),
 'PIT':s('tpl_pit','CROSBY','87',name='Pittsburgh Penguins',nmdy=-2,ey=(66,705),gy=(785,1248),dx=(632,1250),lx=(4,622),sleeve_fill='#141414'),
 'SJS':s('tpl_sjs','CELEBRINI','71',name='San Jose Sharks',ey=(66,705),gy=(785,1248),dx=(632,1250),lx=(4,622)),
 'SEA':s('tpl_sea','BENIERS','10',name='Seattle Kraken',ey=(66,705),gy=(785,1248),dx=(632,1250),lx=(4,622)),
 'STL':s('tpl_stl','THOMAS','18',name='St. Louis Blues',ey=(66,705),gy=(785,1248),dx=(632,1250),lx=(4,622)),
 'TBL':s('tpl_tbl','POINT','21',name='Tampa Bay Lightning',ey=(66,705),gy=(785,1248),dx=(632,1250),lx=(4,622),fix=['necksmooth']),
 'TOR':s('tpl_tor','MATTHEWS','34',name='Toronto Maple Leafs',ey=(66,705),gy=(785,1248),dx=(632,1250),lx=(4,622)),
 'UTA':s('tpl_uta','COOLEY','92',name='Utah Mammoth',ey=(66,705),gy=(785,1248),dx=(632,1250),lx=(4,622)),
 'VAN':s('tpl_van','PETTERSSON','40',name='Vancouver Canucks',ey=(66,705),gy=(785,1248),dx=(632,1250),lx=(4,622)),
 'VGK':s('tpl_vgk','EICHEL','9',name='Vegas Golden Knights',ey=(66,705),gy=(785,1248),dx=(632,1250),lx=(4,622),sleeve_fill='#f4f4f4'),
 'WSH':s('tpl_wsh','WILSON','43',name='Washington Capitals',ey=(66,705),gy=(785,1248),dx=(632,1250),lx=(4,622)),
 'WPG':s('tpl_wpg','SCHEIFELE','55',name='Winnipeg Jets',ey=(66,705),gy=(785,1248),dx=(632,1250),lx=(4,622)),
}
