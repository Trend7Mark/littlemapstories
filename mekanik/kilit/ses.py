# ses.py <out.wav>: voice + sound effects, every hit pinned to a word. Each effect: file, moment of the hit inside it, window kept around it.
import json,subprocess,sys,numpy as np
SR=48000; w=json.load(open('words.json')); N=int((w[-1][1]+1.0)*SR)
def W(s,n=1): return [a for a,_,t in w if t.lower().strip('.,')==s][n-1]
def rd(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,'f4').copy()
FX={'bolt':(1.5,.35,.6),'itme':(1.35,.7,.4),'delme':(1.75,.45,.6),'eskianahtar':(1.7,.2,.3),'tel':(.75,.6,.2),'ege':(2.55,1.0,.3),'giris':(1.25,.6,.4),'ac':(2.1,.3,.7),'takilma':(1.75,.7,.5),'takilma2':(2.8,.1,.6),'pim':(.02,.02,.35),'kapi':(.5,.15,2.0)}
B={}
for k,(h,a,b) in FX.items():
    x=rd(f"sfx/{k.rstrip('2')}.mp3"); i=max(0,int((h-a)*SR)); y=x[i:int((h+b)*SR)]; y=y/np.abs(y).max(); f=int(.03*SR); y[:f//6]*=np.linspace(0,1,f//6); y[-f*3:]*=np.linspace(1,0,f*3); B[k]=(y,min(a,h))
L=[('bolt',W('bolt')-.15,.75),('itme',W('gets'),.5),('itme',W('you')+.1,.6),('delme',W('cut')+.15,.5),
 ('eskianahtar',W('slide')+.35,.55),('tel',W('do')+.1,.35),('eskianahtar',W('gets',2)+.35,.5),('giris',W('inside')-.15,.35),('takilma2',W('inside')+.12,.35),('takilma2',W('inside')+.57,.25),('ege',W('away')+.25,.35),('eskianahtar',W('useless')-.25,.5),('bolt',W('turning')+.05,.4),
 ('pim',W('spring')+.1,.4),('bolt',W('cylinder')+.35,.35),('pim',W('into')+.15,.7),('ac',W('into')+.15,.35),('takilma2',W("can't")+.15,.5),('giris',W('lifts')+.1,.4),('ac',W('clear')+.15,.55),('tel',W('lifts',2)+.1,.3),('ac',W('enough')+.15,.5),
 ('takilma2',W('two'),.4),('giris',W('low')-.05,.35),('takilma2',W('blocks')+.05,.5),('giris',W('high',2)-.05,.35),('takilma2',W('blocks',2)+.05,.5),('giris',W('sits')+.05,.35),('ac',W('turn',2)+.05,.7),
 ('ac',W('guess')+.1,.45)]+[(e,W('five')-.05+i*.2,g) for i in range(5) for e,g in(('pim',.6),('ac',.28))]+[('pim',W('measures')-.1+i*.13,.4) for i in range(5)]+[('giris',W('right')+.1,.5),('ac',W('once')+.25,.8),('giris',W('wrong')+.5,.45),('takilma',W('nothing')+.1,.65),('ac',W('every')-.45,.6),('kapi',W('every')+.12,.6),('bolt',W('every')+.1,.3)]
v=rd('voice.flac'); v=np.pad(v,(0,max(0,N-len(v))))[:N]; fx=np.zeros(N)
for k,t,g in L:
    y,a=B[k]; i=int((t-a)*SR); y=y[max(0,-i):]; i=max(0,i); y=y[:N-i]; fx[i:i+len(y)]+=y*g
r=rd('sfx/yagmur.mp3')[2*SR:]; r/=np.sqrt((r**2).mean()); T=np.arange(N)/SR; ev=np.interp(T,[0,W('and',2)-.2,W('and',2)+.1,W('every')-.25,W('every')],[1,1,0,0,.9]); rr=np.resize(r,N)*ev
rms=np.sqrt((v[np.abs(v)>.01]**2).mean()); k=int(.05*SR); env=np.sqrt(np.convolve(v**2,np.ones(k)/k,'same'))/rms; duck=1/(1+.6*np.clip(env,0,1.3))
m=v+fx*rms*2.7*duck+rr*rms*.085; f=int(.35*SR); m[-f:]*=np.linspace(1,0,f)
m=(m/np.abs(m).max()*.9).astype('f4')
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar',str(SR),'-ac','2',sys.argv[1]],input=m.tobytes()); print(round(N/SR,2),len(L),'efekt')
