# kapak.py <still dir> <out dir>: covers A-E from caption-free stills (KAPAK=1 node three/kareler.mjs ... 0.5 55.2 62.6 63.2 65.0)
import sys; sys.path.insert(0,'/home/user/kamu-iletisim'); from pathlib import Path; from PIL import Image; import lms.kapak as K
I,O=map(Path,sys.argv[1:3]); O.mkdir(exist_ok=True)
C={'A':('00.50','LOCKED OUT?',None,400),'B':('62.60','WHO TOLD','THE LOCK?',420),'C':('65.00','WRONG KEY?','ONE TOOTH',400),'D':('62.60','HOW DOES','IT KNOW?',325),'E':('55.20','YOUR KEY','IS A CODE',420)}
for k,(t,a,b,y) in C.items():
    fr=Image.open(I/f'{t}.jpg').convert('RGBA'); s=190
    while K.F(s).getlength(a)+s/4>980: s-=2
    K.big(fr,a,540,y,s,col=(255,214,64))
    if b: K.pill(fr,b,540,1500 if k in'BCDE' else 1510,(214,48,40),96,rot=-3)
    Path(K.save(fr,str(O/k))).replace(O/f'{k}.png')
K.compare_sheet([str(O/f'{k}.png') for k in C],str(O/'kapaklar.jpg'),w=400)
