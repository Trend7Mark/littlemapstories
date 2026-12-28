"""Run in the asset directory with Python, Pillow, OpenCV and NumPy."""
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

W,H=1280,720
X,Y=np.meshgrid(np.arange(W,dtype='f'),np.arange(H,dtype='f'))
L=Image.Resampling.LANCZOS
rng=np.random.default_rng(42)
def spot(x,y,w,h):
    return np.exp(-((X-x)/w)**2-((Y-y)/h)**2)

def noise(s):
    return cv2.resize(rng.standard_normal((H//s,W//s)).astype('f'),(W,H),interpolation=cv2.INTER_CUBIC)

terrain=sum(noise(s)*s**.78 for s in (2,4,8,16,32,64,128))
gy,gx=np.gradient(terrain)
relief=(gx+gy)*1.65+noise(80)*3
def rgb(arr):
    return Image.fromarray(arr.clip(0,255).astype('uint8'))

def studio(lights):
    v=spot(650,420,660,255)
    a=15+v*(46+relief)+noise(2)*1.3
    bg=a[:,:,None]*[1.02,1,.97]
    for cx,cy,w,h,power in lights:
        bg+=spot(cx,cy,w,h)[:,:,None]*[power,power*.79,power*.58]
    return rgb(bg)

def layer(name,x,y,width,flip=False):
    im=Image.open(name+'.png').convert('RGBA')
    if name=='portrait_elder':
        # Neutralize purple spill in the fine white beard hairs.
        pixels=np.array(im)
        r,g,b=pixels[:,:,:3].astype(float).transpose(2,0,1)
        spill=(r>g)&(b>g)&(np.indices(g.shape)[0]>300)
        pixels[spill,:3]=np.mean(pixels[spill,:3],axis=1,keepdims=True)
        im=Image.fromarray(pixels)
    if flip: im=ImageOps.mirror(im)
    im=im.resize((width,round(width*im.height/im.width)),L)
    mask=Image.new('L',(W,H))
    mask.paste(im.getchannel('A'),(x,y))
    if name in ('white_car','buggy'):
        base=y+im.height
        shade=spot(x+width*.49,base-width*.026,width*.49,width*.047)*.79
        if name=='white_car':
            for u,b in [(.16,.039),(.58,.006),(.94,.085)]:
                shade+=spot(x+width*(1-u if flip else u),base-width*b,width*.096,width*.015)
        else:
            for u in (.104,.41,.54,.68,.91):
                shade+=spot(x+width*u,base-5,width*.055,5)*.8
        canvas.paste('black',(0,0,W,H),Image.fromarray((shade.clip(0,1)*255).astype('uint8')))
    else:
        glow=mask.filter(ImageFilter.GaussianBlur(14)).point(lambda i:i*.36)
        canvas.paste('#ffd18b',(0,0,W,H),glow)
    canvas.paste(im,(x,y),im)

def finish(n,title="WHY WON'T THEY DRIVE?"):
    font=ImageFont.truetype('../../../fonts/PlayfairDisplay-Bold.ttf',320)
    m=Image.new('L',(5600,500))
    draw=ImageDraw.Draw(m)
    for k,c in enumerate(title):
        x=12+font.getlength(title[:k+1])-font.getlength(c)+k*8
        draw.text((x,0),c,255,font,stroke_width=3)
    m=m.crop(m.getbbox()).resize((1196,102 if n!=3 else 119),L)
    mask=Image.new('L',(W,H))
    mask.paste(m,(42,32))
    canvas.paste('black',(0,0,W,H),mask.filter(ImageFilter.GaussianBlur(6)))
    gold=[234,189,96]+(58-Y[:,:,None])*.22
    canvas.paste(rgb(gold),(0,0),mask)
    arr=np.asarray(canvas)*(1-.39*np.clip((Y-596)/132,0,1)**2)[:,:,None]
    if n==1:
        arr*=1-.97*spot(1200,741,212,152)[:,:,None]
    img=rgb(arr+rng.normal(0,1.65,(H,W,1)))
    img.save(f'astra_{n}.jpg',quality=95,subsampling=0)

canvas=studio([(932,385,293,243,94),(304,465,344,176,39)])
layer('white_car',32,271,658,True)
layer('farmer_refusing',640,165,657)
finish(1)

canvas=studio([(320,383,245,228,75),(724,510,151,163,119)])
layer('farmer_refusing',-27,166,660,True)
layer('hand_with_key',643,185,728)
finish(2)

canvas=studio([(646,345,255,193,85),(249,515,233,119,139),(1050,485,224,156,58)])
layer('portrait_elder',391,184,498)
layer('buggy',24,391,458)
layer('white_car',811,384,442)
finish(3,'WHY NO CARS?')
