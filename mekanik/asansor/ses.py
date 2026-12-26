# ses.py <out.wav>: voice + sound effects, every hit pinned to a word. Each effect: file, moment of the hit inside it, window kept before / after it.
import json,re,subprocess,sys,numpy as np
SR=48000; w=json.load(open('words.json')); N=int((w[-1][1]+1.0)*SR)
def W(s,n=1): return [a for a,_,t in w if re.sub(r"[^a-z']",'',t.lower())==s][n-1]
def rd(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,'f4').copy()
FX={'kopma':(.42,.08,1.1),'ding':(.01,.01,1.0),'fren':(.45,.06,.35),'elektrik':(.35,.05,1.2),'kama':(.42,.12,.7),'carks':(.22,.15,1.4),'dusme':(.02,.02,.4),'cene':(.6,.05,.2)}
B={}
for k,(h,a,b) in FX.items():
    x=rd(f'sfx/{k}.mp3'); y=x[int(max(0,h-a)*SR):int((h+b)*SR)]; y=y/np.abs(y).max(); f=int(.004*SR); y[:f]*=np.linspace(0,1,f); f=min(len(y)//3,int(.12*SR)); y[-f:]*=np.linspace(1,0,f); B[k]=(y,min(a,h))
L=[('fren',.12,.35),('ding',W('elevator')+.05,.45),('kopma',W('snaps')+.12,.95),('dusme',W('snaps')+.2,.6)]
L+=[('cene',W('several')-.2+i*.17,.5) for i in range(5)]+[('cene',W('far')+.05+i*.13,.22) for i in range(7)]
L+=[('fren',W('wheel')-.2,.5),('fren',W('counterweight')+.38,.6),('fren',W('heavier'),.45),('cene',W('go')+.1,.5),('dusme',W('go')+.25,.7),('dusme',W('up'),.5),
 ('cene',W('add')+.05,.4),('fren',W('shut')+.08,.95),('cene',W('holds')+.2,.6),('elektrik',W('cut'),.7),('fren',W('cut')+.2,.9),('fren',W('locks')+.05,.6)]
L+=[('kopma',W('every')+i*.27,.5) for i in range(5)]+[('dusme',W('breaks')+.18,.7),('dusme',W("can't")+.05,.55),('fren',W('brakes')+.1,.6),('cene',W('wedges')+.45,.4),('dusme',W('speed'),.7),
 ('cene',W('tied')+.05,.45),('carks',W('spins'),.3),('carks',W('too')+.1,.55),('cene',W('out'),.4),('cene',W('clamp')+.12,1.0),('fren',W('clamp')+.14,.75),('kama',W('bite')+.08,.85),('fren',W('bite')+.3,.8),('kopma',W('snaps',2)+.03,.7),('dusme',W('fall',2),.6),('kopma',W('falling')-.02,.8),('kama',W('stops',2)-.02,.9),('fren',W('stops',2)+.3,.9)]
v=rd('voice.flac'); v=np.pad(v,(0,max(0,N-len(v))))[:N]; fx=np.zeros(N)
for k,t,g in L:
    y,a=B[k]; i=int((t-a)*SR); y=y[max(0,-i):]; i=max(0,i); y=y[:N-i]; fx[i:i+len(y)]+=y*g
# machine hum: only while the machine really runs
r=rd('sfx/makine.mp3')[SR:28*SR]; r/=np.sqrt((r**2).mean()); T=np.arange(N)/SR; P=[]
for a,b,g in[(W('but'),W('so',2),1.2),(W('so',2),W('let'),.6),(W('holds')+.2,W('cut'),1.0),(W('thin'),W('too'),.7)]: P+=[(a-.1,0),(a+.1,g),(b-.05,g),(b+.12,0)]
P.sort(); ev=np.interp(T,[p[0] for p in P],[p[1] for p in P]); rr=np.resize(r,N)*ev
# wind on every fall; it rises until the cut or the stop
z=rd('sfx/ruzgar.mp3'); z=z/np.sqrt((z**2).mean())
for a,b,g in[(W('snaps')+.15,W('so')-.1,.9),(W('breaks')+.15,W('now')-.1,.8),(W('go')+.1,W('so',3)-.1,.9),(W("can't")-.05,W('so',4)-.1,1.0),(W('but',4)-.1,W('thin')-.1,.9),(W('snaps',2)+.05,W('in',2)-.1,1.0),(W('falling'),W('stops',2)-.1,1.1)]:
    n=int((b-a)*SR); y=z[max(0,len(z)-int(.3*SR)-n):][:n].copy(); n=len(y); f=int(.05*SR); e=np.linspace(.35,1,n); e[:f]*=np.linspace(0,1,f); e[-f:]*=np.linspace(1,0,f); i=int(a*SR); rr[i:i+n]+=y*e*g*2.2
rms=np.sqrt((v[np.abs(v)>.01]**2).mean()); k=int(.05*SR); env=np.sqrt(np.convolve(v**2,np.ones(k)/k,'same'))/rms; duck=1/(1+.6*np.clip(env,0,1.3))
m=v+fx*rms*2.7*duck+rr*rms*.1; f=int(.35*SR); m[-f:]*=np.linspace(1,0,f); m=(m/np.abs(m).max()*.9).astype('f4')
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar',str(SR),'-ac','2',sys.argv[1]],input=m.tobytes()); print(round(N/SR,2),len(L),'efekt')
