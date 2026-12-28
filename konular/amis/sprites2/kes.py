import sys,numpy as np,cv2
Y,O,P=sys.argv[1:]
def save(n,a,flip=False):
    al=a[...,3]; k,l,st,_=cv2.connectedComponentsWithStats((al>40).astype(np.uint8)); keep=np.isin(l,[i for i in range(1,k) if st[i,4]>60]); al[~cv2.dilate(keep.astype(np.uint8),np.ones((3,3))).astype(bool)]=0
    ys,xs=np.where(al>12); a=a[max(0,ys.min()-2):ys.max()+3,max(0,xs.min()-2):xs.max()+3]; a=a[:,::-1] if flip else a; cv2.imwrite(f'{O}/{n}.png',a); print(n,a.shape[1::-1],end='; ')
a=cv2.imread(Y+'/p1.png',-1); print('p1',a.shape,a[...,3].min() if a.shape[2]==4 else '-')
for n,x0,x1 in (('elder',10,184),('ruth',184,384),('eli_stand',398,576),('girl_teen',590,766),('boy_teen',790,940)): save(n,a[:,int(x0*1.6):int(x1*1.6)].copy())
def key(p):
    f=cv2.imread(f'{Y}/{p}.png')[...,:3].astype(np.float32); b,g,r=f[...,0],f[...,1],f[...,2]; bg=np.median(f[:20].reshape(-1,3),0); M=min(bg[0],bg[2])-bg[1]
    m=np.minimum(r,b)-g; al=1-np.clip((m-6)/(M*.93-6),0,1); al=np.where(al>.94,1,al); c=(f-bg*(1-al[...,None]))/np.maximum(al[...,None],.08); ex=np.clip(np.minimum(c[...,0],c[...,2])-c[...,1]-14,0,None)*(al<.999); c[...,0]-=ex; c[...,2]-=ex
    return np.dstack([np.clip(c,0,255),al*255]).astype(np.uint8)
S={'p2':(('eli_think',30,180,60,480),('workshop',225,445,60,480),('car_ride',462,956,180,380)),'p3':(('family',128,336,0,256),('worship',494,930,50,270),('barn_raising',34,448,258,532),('buggy',480,938,315,500)),'p4':(('farmhouse',14,312,14,248),('barn',340,682,0,255),('school',718,942,8,254),('phone_hut',84,286,262,522),('telephone',408,576,270,514),('power_pole',706,902,256,532))}
for p,L in S.items():
    k=key(p)
    for n,x0,x1,y0,y1 in L: save(n,k[int(y0*1.6):int(y1*1.6),int(x0*1.6):int(x1*1.6)].copy(),n=='car_ride')
if P!='-': m=cv2.imread(Y+'/lanc.png').astype(np.float32); m=np.float32((140,196,180))*.22+m*.78; m=cv2.GaussianBlur(m,(0,0),1.1); cv2.imwrite(P+'/lanc.png',np.clip(m,0,255).astype(np.uint8))
# ---- second set (28 Dec): history, youth, objects, poses. q1, q3, q4 come with alpha; q2 is keyed with a softer rule because of the plum shirts
def cut(p, L, soft=False):
    a=cv2.imread(f'{Y}/{p}.png',-1)
    if soft:
        f=a[...,:3].astype(np.float32); bg=np.median(f[:6].reshape(-1,3),0); M=min(bg[0],bg[2])-bg[1]; m=np.minimum(f[...,0],f[...,2])-f[...,1]; al=1-np.clip((m-85)/(M*.9-85),0,1); near=cv2.dilate((al<.5).astype(np.uint8),np.ones((5,5)))>0
        c=(f-bg*(1-al[...,None]))/np.maximum(al[...,None],.1); ex=np.clip(np.minimum(c[...,0],c[...,2])-c[...,1]-8,0,None)*(near&(al<.97)); c[...,0]-=ex; c[...,2]-=ex; a=np.dstack([np.clip(c,0,255),al*255]).astype(np.uint8)
    for n,x0,x1,y0,y1 in L: save(n,a[y0:y1,x0:x1].copy())
cut('q1',(('villagers_1525',165,612,0,420),('couple_1700',918,1340,0,420),('family_flee',95,685,425,840),('ship',795,1490,424,850)))
cut('q2',(('choice',232,444,0,452),('leaving',590,925,0,452),('couple_apart',1072,1330,0,450),('singing',12,812,470,835),('volleyball',860,1520,445,864)),True)
cut('q3',(('car_old',0,636,40,385),('radio_tv',652,1125,95,372),('tv',1170,1515,95,372),('solar',60,490,436,830),('lantern',645,870,410,825),('tractor',955,1510,450,828)))
cut('q4',(('elder2',20,332,90,750),('konusan',360,772,90,745),('genc_cift',835,1204,135,745),('eli_kol',1288,1508,90,748)))
