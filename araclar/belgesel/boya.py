# elevation -> painted documentary relief (dark teal sea, warm parchment-olive land)
import sys,pickle,math,numpy as np,cv2,shapely,shapefile
from shapely.geometry import shape,box
CEN='census/'
def mask(name,z,X0,Y0,h,w):
    f=256*2**z
    def px(c): lon,lat=c[:,0],c[:,1]; return np.stack([(lon+180)/360*f-X0*256,(1-np.log(np.tan(np.radians(lat))+1/np.cos(np.radians(lat)))/np.pi)/2*f-Y0*256],-1)
    lon0=X0/2**z*360-180; lon1=lon0+w/f*360
    if name in('nyc','ny2','brooklyn'): P=[shape(r.shape.__geo_interface__) for r in shapefile.Reader(CEN+'cb_2023_us_county_500k/cb_2023_us_county_500k').iterShapeRecords() if r.record['STUSPS'] in('NY','NJ','CT','PA')]
    else: P=[shapely.transform(g,lambda c:np.stack([c[:,0],np.degrees(2*np.arctan(np.exp(np.radians(c[:,1])))-np.pi/2)],-1)) for _,g in pickle.load(open('/home/user/kamu-iletisim/data/poly10.pkl','rb'))]
    m=np.zeros((h,w),np.uint8); b=(lon0-1,-85,lon1+1,84)
    for g in P:
        g=shapely.clip_by_rect(g,*b)
        for q in (g.geoms if hasattr(g,'geoms') else [g]):
            if q.geom_type!='Polygon' or q.is_empty: continue
            t=np.zeros_like(m) if q.interiors else m
            cv2.fillPoly(t,[np.round(px(np.array(q.exterior.coords))*16).astype(np.int32)],255,cv2.LINE_AA,4)
            if q.interiors:
                cv2.fillPoly(t,[np.round(px(np.array(i.coords))*16).astype(np.int32) for i in q.interiors],0,cv2.LINE_AA,4); m=np.maximum(m,t)
    if name not in('nyc','ny2','brooklyn'):
        for r in shapefile.Reader('lakes/ne_10m_lakes').iterShapeRecords():
            if r.record['scalerank']>(1 if name in('dunya','atlantik') else 3): continue
            g=shapely.clip_by_rect(shape(r.shape.__geo_interface__),*b)
            for q in (g.geoms if hasattr(g,'geoms') else [g]):
                if q.geom_type=='Polygon' and not q.is_empty: t=np.zeros_like(m); cv2.fillPoly(t,[np.round(px(np.array(q.exterior.coords))*16).astype(np.int32)],255,cv2.LINE_AA,4); m=np.minimum(m,255-t)
    if name in('nyc','ny2','brooklyn'):
        import glob
        for ff in glob.glob(CEN+'*_areawater/*.shp'):
            for r in shapefile.Reader(ff[:-4]).iterShapeRecords():
                if r.record['AWATER']<(3e4 if name=='brooklyn' else 6e5): continue
                g=shape(r.shape.__geo_interface__)
                for q in (g.geoms if hasattr(g,'geoms') else [g]):
                    a=np.round(px(np.array(q.exterior.coords))*16).astype(np.int32)
                    if a[:,0].max()<0 or a[:,1].max()<0 or a[:,0].min()>w*16 or a[:,1].min()>h*16: continue
                    t=np.zeros_like(m); cv2.fillPoly(t,[a],255,cv2.LINE_AA,4)
                    if q.interiors: cv2.fillPoly(t,[np.round(px(np.array(i.coords))*16).astype(np.int32) for i in q.interiors],0,cv2.LINE_AA,4)
                    m=np.minimum(m,255-t)
    return m,px
def paint(name,ex):
    E=np.load(name+'.npy'); z,X0,Y0=map(int,open(name+'.txt').read().split()); h,w=E.shape
    M,px=mask(name,z,X0,Y0,h,w); land=M>127
    city=name in('nyc','ny2','brooklyn')
    res=156543/2**z*np.cos(np.radians(48))
    if city: E=np.where(land,np.maximum(E,2),-cv2.distanceTransform((~land).astype(np.uint8),cv2.DIST_L2,5)*res/60).astype(np.float32)
    else: E=np.where(land,np.maximum(E,1),np.minimum(E,-3))
    S=cv2.GaussianBlur(np.maximum(E,0),(0,0),2.2 if name=='brooklyn' else 1.0); L=np.clip(S,0,None)
    def shade(A,ex,az):
        gx=cv2.Sobel(A,cv2.CV_32F,1,0,ksize=3)/8/res*ex; gy=cv2.Sobel(A,cv2.CV_32F,0,1,ksize=3)/8/res*ex; n=np.sqrt(gx*gx+gy*gy+1); a=np.radians(az); alt=np.radians(42)
        return (np.sin(alt)+np.cos(alt)*(-np.sin(a)*gx+np.cos(a)*gy)*-1*-1)/n
    sh=.6*shade(L,ex,315)+.4*shade(cv2.GaussianBlur(L,(0,0),5),ex*1.6,315); sh=np.clip(sh/np.sin(np.radians(42)),.35,1.75)
    st=[(0,(126,134,98)),(120,(146,148,106)),(300,(172,162,116)),(700,(178,150,106)),(1500,(158,126,92)),(2600,(200,188,170)),(4500,(236,232,226))]
    k=[s[0] for s in st]; C=np.stack([np.interp(L,k,[s[1][c] for s in st]) for c in range(3)],-1)
    C=C*sh[...,None]**.9
    D=np.clip(-cv2.GaussianBlur(E,(0,0),2),0,None); k=[0,60,200,2000,6000]; q=[(74,116,122),(58,100,112),(44,82,98),(30,60,80),(22,46,66)]
    O=np.stack([np.interp(D,k,[s[c] for s in q]) for c in range(3)],-1)*np.clip(shade(cv2.GaussianBlur(np.minimum(E,0),(0,0),3),ex*.35,315)/np.sin(np.radians(42)),.8,1.2)[...,None]
    m=(cv2.GaussianBlur(M,(0,0),.7).astype(np.float32)/255)[...,None]
    near=cv2.GaussianBlur((E>0).astype(np.float32),(0,0),9)[...,None]; O=O*(1+.22*near)
    if name=='brooklyn':
        L1=np.zeros((h,w),np.uint8); L2=L1.copy()
        for k in ('047','061','081'):
            for r in shapefile.Reader(CEN+f'tl_2023_36{k}_roads/tl_2023_36{k}_roads').iterShapeRecords():
                big=r.record['MTFCC'] in('S1100','S1200'); c=np.round(px(np.array(r.shape.points))*16).astype(np.int32)
                if len(c)>1: cv2.polylines(L2 if big else L1,[c],False,255,2 if big else 1,cv2.LINE_AA,4)
        for l,a in ((L1,.30),(L2,.55)): u=(l/255.*a)[...,None]; C=C*(1-u)+np.array((226,214,176))*u
    I=O*(1-m)+C*m
    r=np.random.default_rng(3); n=cv2.GaussianBlur(r.normal(0,1,(h,w)).astype(np.float32),(0,0),1.2); I*=1+.035*(n/n.std())[...,None]
    I=np.clip(I,0,255).astype(np.uint8); cv2.imwrite(name+'.png',I[...,::-1]); print(name,I.shape,flush=True)
paint(sys.argv[1],float(sys.argv[2]))
