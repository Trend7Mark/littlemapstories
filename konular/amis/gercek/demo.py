# Realistic documentary demo (first 54 s). Run inside this folder: python3 demo.py kare <t...> | video <frame a> <frame b>
# Maps: NASA Blue Marble (public domain) and Sentinel-2 cloudless 2016 by EOX (CC BY 4.0, credit on screen). Scenes: Figma image models.
import sys,math,os,subprocess,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1)
W,H,FPS,END=1920,1080,30,54.2
R='/home/user/kamu-iletisim'; FN={'play':'PlayfairDisplay-Bold','osw':'Oswald-Medium'}
cl=lambda x:min(1,max(0,x)); ez=lambda x:(lambda u:u*u*(3-2*u))(cl(x))
GOLD=(232,190,110); CREAM=(250,247,238)
def img(p): return cv2.imread(p).astype(np.float32)
# --- photo shots: file, t0, t1, (cx,cy,zoom) start -> end, mist, dust, gain
SH=[('c1.jpg',0,2.0,(.5,.5,1.03),(.485,.49,1.10),.10,0,1),
('car.jpg',2.0,5.05,(.68,.52,1.56),(.69,.54,1.68),0,.5,1),
('g5.jpg',5.05,6.98,(.48,.5,1.04),(.52,.5,1.12),0,.45,1.12),
('g6.jpg',6.98,10.72,(.50,.5,1.03),(.40,.53,1.24),.14,0,1),
('g7.jpg',10.72,13.42,(.45,.5,1.04),(.55,.52,1.14),0,0,1.25),
('h2.jpg',13.42,16.3,(.54,.5,1.12),(.46,.5,1.05),0,.8,1),
('f2.jpg',16.3,21.3,(.5,.5,1.02),(.52,.49,1.13),0,0,1),
('f2.jpg',21.3,24.3,(.26,.52,1.75),(.24,.52,1.95),0,0,1),
('f1.jpg',49.95,99,(.68,.5,1.62),(.68,.49,1.44),.16,0,1)]
_c={}
def src(p):
    if p not in _c: _c[p]=img(p)
    return _c[p]
_n=cv2.GaussianBlur(np.random.default_rng(3).random((540,2600)).astype(np.float32),(0,0),70,sigmaY=26); _n=(_n-_n.min())/(_n.max()-_n.min())
_d=np.random.default_rng(5).random((70,5))
def photo(s,t):
    p,a,b,k0,k1,mist,dust,g=s; b=min(b,END); u=(t-a)/(b-a); u=u+.0*u
    cx,cy,z=[k0[i]+(k1[i]-k0[i])*u for i in range(3)]; I=src(p); h,w=I.shape[:2]; s0=max(W/w,H/h)*z
    hw,hh=W/2/s0,H/2/s0; X=min(max(cx*w,hw+1),w-hw-1); Y=min(max(cy*h,hh+1),h-hh-1)
    f=cv2.warpAffine(I,np.float32([[s0,0,W/2-X*s0],[0,s0,H/2-Y*s0]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)*g
    if mist:
        o=200+t*16; m=cv2.warpAffine(_n,np.float32([[1,0,-o%600-600],[0,1,0]]),(960,540),borderMode=cv2.BORDER_REFLECT); m=cv2.resize(m,(W,H))
        yy=np.linspace(0,1,H,dtype=np.float32)[:,None]; m=m*np.exp(-((yy-.55)/.17)**2)*mist*1.6; f=f*(1-m[...,None])+np.float32((214,222,232))*m[...,None]
    if dust:
        L=np.zeros((270,480),np.float32)
        for x,y,v,r,q in _d: cv2.circle(L,(int(((x+t*.012*(v-.3))%1)*480*8),int(((y-t*.010*(.4+v))%1)*270*8)),int((.5+r*1.1)*8),float(.25+.6*q*(.6+.4*math.sin(t*1.7+q*9))),-1,cv2.LINE_AA,3)
        L=cv2.resize(cv2.GaussianBlur(L,(0,0),.9),(W,H)); f+=L[...,None]*np.float32((150,200,235))*dust*.55
    return f
# --- satellite map, view = width in degrees of longitude, centred on the farm
LA=[('b26.jpg',26,1),('b11.jpg',11,1),('e4.6.jpg',4.6,.54),('e2.7.jpg',2.7,1),('e1.1.jpg',1.1,1)]
_M=[]
def maps():
    if _M: return _M
    I=[img(p) for p,_,_ in LA]
    for i in range(len(LA)-2,-1,-1):            # colours of the wide pictures follow the close ones
        k=LA[i+1][1]*LA[i+1][2]/LA[i][1]/2; k2=LA[i+1][2]/2; h,w=I[i].shape[:2]
        a=I[i][int(h*(.5-k)):int(h*(.5+k)),int(w*(.5-k)):int(w*(.5+k))]; h,w=I[i+1].shape[:2]; b=I[i+1][int(h*(.5-k2)):int(h*(.5+k2)),int(w*(.5-k2)):int(w*(.5+k2))]
        g=np.clip(b.mean((0,1))/np.maximum(a.mean((0,1)),1),.6,3.2); I[i]=255*(1-np.exp(-I[i]*g/215)) if g.max()>1.15 else I[i]*g
    for im,(p,w,c) in zip(I,LA):   # one common grade: brighter, a little warmer
        x=255*(1-np.exp(-im*np.float32((1.35,1.9,2.45))/255)); g=x.mean(2,keepdims=True); x=g+(x-g)*1.12; P=[x]
        while P[-1].shape[1]>400: P.append(cv2.pyrDown(P[-1]))
        _M.append((P,w,c))
    return _M
def world(v):
    M=maps(); out=None
    for i,(P,w,c) in enumerate(M):
        a=1. if i==0 else ez((w*c*.97-v)/(w*c*.27))     # a closer picture fades in only when it fills the screen
        if a<=0 or (i+1<len(M) and v<M[i+1][1]*M[i+1][2]*.70): continue
        s=W*w/v/P[0].shape[1]; k=0
        while s<.6 and k<len(P)-1: s*=2; k+=1
        h,ww=P[k].shape[:2]; f=cv2.warpAffine(P[k],np.float32([[s,0,W/2-ww/2*s],[0,s,H/2-h/2*s]]),(W,H),flags=cv2.INTER_CUBIC if s>1 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
        out=f if out is None else out*(1-a)+f*a
    return out
def view(t):
    a,b=math.log(20),math.log(.80)
    if t<41.9: return math.exp(a+(b-a)*ez((t-24.3)/3.1))*(1-.0022*max(0,t-27.4))
    e=math.log(.8*(1-.0022*14.5)); return math.exp(e+(math.log(2.1)-e)*ez((t-42.2)/2.6))*(1+.004*max(0,t-44.8))
PX=lambda v:W/v      # px per degree of longitude; km -> px
def km(d,v): return d/(111.32*.7656)*PX(v)
PT=[('parents',33.9,-128,.60),('cousins',34.8,-38,.62),('school',35.7,-172,.66),('church',36.6,28,.66),('neighbor',37.7,122,.72)]
def lin(f,fn,blur=7):
    L=np.zeros((H,W,4),np.float32); I=Image.new('RGBA',(W*2,H*2),(0,0,0,0)); fn(ImageDraw.Draw(I)); a=np.asarray(I.resize((W,H),1)).astype(np.float32); al=a[...,3:]/255; pm=a[...,:3]*al
    ga=cv2.GaussianBlur(al,(0,0),blur)[...,None]; gp=cv2.GaussianBlur(pm,(0,0),blur); f=f*(1-ga*.6)+gp[...,::-1]*.6; return f*(1-al)+pm[...,::-1]
_t={}
def txt(f,x,y,s,k,sz,col=CREAM,al=1,tr=0,an='l'):
    if al<=.003: return f
    key=(s,k,sz,col,tr)
    if key not in _t:
        F=ImageFont.truetype(f'{R}/fonts/{FN[k]}.ttf',sz); w=int(sum(F.getlength(c)+tr for c in s) if tr else F.getlength(s)); P=40; I=Image.new('L',(w+2*P,int(sz*1.5)+2*P)); d=ImageDraw.Draw(I)
        if tr:
            X=P
            for c in s: d.text((X,P),c,font=F,fill=255); X+=F.getlength(c)+tr
        else: d.text((P,P),s,font=F,fill=255)
        m=np.asarray(I,np.float32)/255; _t[key]=(m,np.clip(cv2.GaussianBlur(m,(0,0),8)*1.4,0,.62),w,P)
    m,sh,w,P=_t[key]; X=x-P-(w/2 if an=='m' else 0); A=np.float32([[1,0,X],[0,1,y-P]])
    x0,y0=max(0,int(X)),max(0,int(y-P)); x1,y1=min(W,int(X)+m.shape[1]+2),min(H,int(y-P)+m.shape[0]+2)
    if x1<=x0 or y1<=y0: return f
    A[0,2]-=x0; A[1,2]-=y0; a=cv2.warpAffine(m,A,(x1-x0,y1-y0))[...,None]*al; s_=cv2.warpAffine(sh,A,(x1-x0,y1-y0))[...,None]*al
    r=f[y0:y1,x0:x1]; r=r*(1-s_)+np.float32((14,12,10))*s_; f[y0:y1,x0:x1]=r*(1-a)+np.float32(col[::-1])*a; return f
def fa(t,a,b,i=.35,o=.35): return min(ez((t-a)/i),ez((b-t)/o))
def tmap(t):
    v=view(t); f=world(v); C=(W/2,H/2)
    f=f*1.02
    d=ez((t-27.1)/3.6); bo=cl((t-42.35)/1.5); r=km(13.4,v)*(1+1.5*(1-(1-bo)**2)); al=1-ez(bo/.95)
    if t>27.0:
        def g(D):
            if al>0 and d>0:
                D.arc([2*(C[0]-r),2*(C[1]-r),2*(C[0]+r),2*(C[1]+r)],-90,-90+360*d,fill=(245,205,120,int(255*al)),width=9)
            q=ez((t-28.2)/.3); D.ellipse([2*C[0]-15*q,2*C[1]-15*q,2*C[0]+15*q,2*C[1]+15*q],fill=(255,240,210,255))
            for n,tt,an,rr in PT:
                q=ez((t-tt)/.3); R0=km(13.4*rr,v)*(1+4.5*bo**2); o=1-ez((bo-.5)/.5); x,y=C[0]+R0*math.cos(math.radians(an)),C[1]+R0*math.sin(math.radians(an))
                if q>0 and o>0:
                    D.line([2*C[0],2*C[1],2*(C[0]+(x-C[0])*q),2*(C[1]+(y-C[1])*q)],fill=(255,240,210,int(130*o)),width=4); D.ellipse([2*x-11*q,2*y-11*q,2*x+11*q,2*y+11*q],fill=(255,240,210,int(255*o)))
            for n,tt,dx,dy in FAR:
                q=ez((t-tt)/.7)
                if q>0:
                    x,y=C[0]+km(dx,v),C[1]+km(dy,v); P=[(2*(C[0]+(x-C[0])*q*i/40),2*(C[1]+(y-C[1])*q*i/40-70*math.sin(math.pi*q*i/40)*1)) for i in range(41)]
                    D.line(P,fill=(245,205,120,235),width=7,joint='curve')
                    if q>.97: D.ellipse([2*x-13,2*y-13-0,2*x+13,2*y+13],fill=(255,240,210,255))
        f=lin(f,g)
    f=txt(f,C[0],C[1]+14,'the farm','play',46,al=fa(t,28.3,99),an='m')
    for n,tt,an,rr in PT:
        R0=km(13.4*rr,v)*(1+4.5*bo**2); x,y=C[0]+R0*math.cos(math.radians(an)),C[1]+R0*math.sin(math.radians(an)); f=txt(f,x,y-66,n,'play',42,al=ez((t-tt)/.3)*(1-ez((bo-.1)/.4)),an='m')
    for n,tt,dx,dy in FAR:
        x,y=C[0]+km(dx,v),C[1]+km(dy,v); a=ez((t-tt-.4)/.4); f=txt(f,x,y+16,n,'play',50,al=a,an='m'); f=txt(f,x,y+84,'1 HOUR AWAY','osw',28,GOLD,a,3,'m')
    f=txt(f,110,850,'Lancaster County','play',72,al=fa(t,26.2,33)); f=txt(f,114,955,'PENNSYLVANIA, USA','osw',30,GOLD,fa(t,26.4,33),4)
    f=txt(f,110,890,'as far as a horse can go','play',46,GOLD,fa(t,33.3,41.9)) if 0 else f
    return txt(f,1290,1040,'Imagery: NASA Blue Marble, Sentinel-2 cloudless 2016 by EOX (Copernicus data)','osw',17,(225,225,220),.6)
FAR=[('work',44.6,-52,-19),('shop',46.1,50,-22),('live',47.4,-6,34)]
TX=[(.35,1.95,1080,130,"He won't own a car.",'play',84,CREAM,0),
(2.5,5.0,110,110,'But he may pay for a ride.','play',72,CREAM,0),
(5.4,6.95,110,900,'No telephone inside.','play',72,CREAM,0),
(8.4,10.65,1010,150,'The phone hut','play',78,CREAM,0),(8.7,10.65,1014,262,'AT THE END OF THE LANE','osw',32,GOLD,4),
(11.5,13.35,110,850,'Not on the grid.','play',78,CREAM,0),
(14.6,16.25,1180,830,'Power tools.','play',78,CREAM,0),(14.95,16.25,1184,940,'RUN ON COMPRESSED AIR','osw',32,GOLD,4),
(16.7,19.05,90,840,"So what's the rule?",'play',84,CREAM,0),
(19.7,21.25,90,840,'The Old Order Amish','play',84,CREAM,0),
(23.0,24.25,700,130,'Evil? No.','play',84,CREAM,0),
(52.4,54.6,110,790,'Not the engine.','play',84,CREAM,0),(53.55,54.9,110,900,'The distance.','play',84,GOLD,0)]
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); VG=(1-.30*np.clip(((xx/W-.5)**2+(yy/H-.5)**2)*2,0,1))[...,None]
GR=cv2.GaussianBlur(np.random.default_rng(1).normal(0,5.5,(H+300,W+300)).astype(np.float32),(0,0),.8)
def pic(t,i):
    return tmap(t) if i=='m' else photo(SH[i],t)
SEQ=[(s[1],i) for i,s in enumerate(SH[:8])]+[(24.3,'m'),(49.95,8)]
def frame(n):
    t=n/FPS; j=max(k for k,(a,_) in enumerate(SEQ) if a<=t+1e-6); f=pic(t,SEQ[j][1]); X=.30; u=(t-SEQ[j][0])/X
    if j and u<1: f=pic(t,SEQ[j-1][1])*(1-ez(u))+f*ez(u)
    f=np.clip(f,0,None)*VG
    for a,b,x,y,s,k,sz,c,tr in TX: 
        if a<=t<=b: f=txt(f,x,y,s,k,sz,c,fa(t,a,b,.3,.25),tr)
    gx,gy=(n*97)%300,(n*61)%300; f=f+GR[gy:gy+H,gx:gx+W,None]; f*=ez((t+.25)/.3)*1.0
    if t>53.95: f*=1-ez((t-53.95)/.25)*.0
    return np.clip(f,0,255).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='kare':
        T=[float(x) for x in sys.argv[2:]]; o=np.zeros((360*math.ceil(len(T)/3),1920,3),np.uint8)
        for i,t in enumerate(T): o[i//3*360:i//3*360+360,i%3*640:i%3*640+640]=cv2.resize(frame(int(t*FPS)),(640,360),interpolation=cv2.INTER_AREA)
        cv2.imwrite('demo_'+os.environ.get('AD','k')+'.jpg',o,[1,90])
    else:
        a,b=int(sys.argv[2]),int(sys.argv[3]); p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset veryfast -crf 17 -threads 1 -pix_fmt yuv420p d_{a:05d}.mp4'.split(),stdin=subprocess.PIPE)
        for n in range(a,b): p.stdin.write(frame(n).tobytes())
        p.stdin.close(); p.wait()
