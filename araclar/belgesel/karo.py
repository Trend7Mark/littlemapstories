# terrain tiles (public terrarium elevation) -> float32 mosaics in web mercator
import sys,os,io,urllib.request,concurrent.futures as cf,numpy as np
from PIL import Image
def get(z,x,y):
    n=2**z; p=f't/{z}_{x%n}_{y}.png'
    if not os.path.exists(p):
        for k in range(4):
            try: d=urllib.request.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x%n}/{y}.png',timeout=20).read(); open(p,'wb').write(d); break
            except Exception as e: err=e
        else: raise err
    a=np.asarray(Image.open(p).convert('RGB')).astype(np.float32); return a[...,0]*256+a[...,1]+a[...,2]/256-32768
os.makedirs('t',exist_ok=True)
import math
def tx(lon,z): return (lon+180)/360*2**z
def ty(lat,z): return (1-math.log(math.tan(math.radians(lat))+1/math.cos(math.radians(lat)))/math.pi)/2*2**z
ARG=[(q[0],int(q[1]),*map(float,q[2:])) for q in (x.split(',') for x in sys.argv[1:])]      # python karo.py iran,8,33,65,41,21 ... : only these regions (name,z,lon0,lon1,top,bottom)
for name,z,l0,l1,t,b in ARG or (('dunya',4,-180,180,78,-58),('avrupa',7,-12,45,62,40),('atlantik',5,-100,60,70,20),('nyc',10,-75.2,-73.0,41.8,40.2)):
    X0,X1,Y0,Y1=int(tx(l0,z)),int(math.ceil(tx(l1,z))),int(ty(t,z)),int(math.ceil(ty(b,z)))
    J=[(x,y) for y in range(Y0,Y1) for x in range(X0,X1)]
    with cf.ThreadPoolExecutor(24) as ex: R=list(ex.map(lambda q:get(z,*q),J))
    M=np.zeros(((Y1-Y0)*256,(X1-X0)*256),np.float32)
    for (x,y),r in zip(J,R): M[(y-Y0)*256:(y-Y0+1)*256,(x-X0)*256:(x-X0+1)*256]=r
    np.save(name+'.npy',M); open(name+'.txt','w').write(f'{z} {X0} {Y0}'); print(name,M.shape,M.min(),M.max(),len(J),flush=True)
