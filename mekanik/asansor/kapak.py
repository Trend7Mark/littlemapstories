# kapak.py <still dir> <out dir>: covers A-E from caption-free stills (KAPAK=1 FILM=.../film.html node ../kilit/three/kareler.mjs ... 1080 22.6 32.05 34.2 61.4 64.35)
import sys; sys.path.insert(0,'/home/user/kamu-iletisim'); from pathlib import Path; from PIL import Image; import lms.kapak as K
I,O=map(Path,sys.argv[1:3]); O.mkdir(parents=True,exist_ok=True)
C={'A':('32.05','ROPE SNAPS','NOW WHAT?',330,1535),'B':('22.60','FALL UP?','YES, REALLY',1395,1560),'C':('61.40','DO YOU FALL?',None,300,0),'D':('64.35','NO ROPES','NO CRASH',1405,1562),'E':('34.20','TOO FAST?','THAT SAVES YOU',1405,1565)}
for k,(t,a,b,y,yb) in C.items():
    fr=Image.open(I/f'{t}.jpg').convert('RGBA'); s=190
    while K.F(s).getlength(a)+s/4>980: s-=2
    K.big(fr,a,540,y,s,col=(255,214,64))
    if b: K.pill(fr,b,540,yb,(214,48,40),92,rot=-3)
    Path(K.save(fr,str(O/k))).replace(O/f'{k}.png')
K.compare_sheet([str(O/f'{k}.png') for k in C],str(O/'kapaklar.jpg'),w=400)
