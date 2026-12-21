import numpy as np,json,wave
SR=48000;END=135.5;N=int(SR*END)
rng=np.random.default_rng(3)
def env(n,a,d): t=np.arange(n)/SR; return np.minimum(1,t/a)*np.exp(-t/d)
# ---- music: 86 bpm lo-fi e-piano + soft drums
bpm=86;beat=60/bpm;bar=4*beat
mus=np.zeros(N)
ch=[[48,52,55,59],[45,48,52,55],[41,45,48,52],[43,47,50,53]]  # Cmaj7 Am7 Fmaj7 G7
f=lambda m:440*2**((m-69)/12)
def ep(freq,dur,vel=0.12):
    n=int(dur*SR);t=np.arange(n)/SR
    s=np.sin(2*np.pi*freq*t)+0.35*np.sin(2*np.pi*2*freq*t)*np.exp(-t*3)+0.1*np.sin(2*np.pi*3*freq*t)*np.exp(-t*6)
    return vel*s*env(n,0.01,dur*0.6)*(1+0.15*np.sin(2*np.pi*4.5*t))
t=0;i=0
while t<END:
    c=ch[i%4];s=int(t*SR)
    for k,m in enumerate(c):
        for hit in (0,2.5):
            x=ep(f(m+12),bar*0.6,0.05); a=s+int((hit*beat+k*0.012)*SR); b=min(N,a+len(x))
            if a<N: mus[a:b]+=x[:b-a]
    x=ep(f(c[0]-12),bar*0.9,0.12); b=min(N,s+len(x)); mus[s:b]+=x[:b-s]
    for bt in range(4):
        a=s+int(bt*beat*SR)
        if bt in (0,2):
            n=int(0.25*SR);tt=np.arange(n)/SR;k_=0.5*np.sin(2*np.pi*(50+80*np.exp(-tt*30))*tt)*np.exp(-tt*12)
        else:
            n=int(0.2*SR);k_=0.18*rng.standard_normal(n)*env(n,0.002,0.05)
        b=min(N,a+n)
        if a<N: mus[a:b]+=k_[:b-a]
        for h in (0,0.5):
            a2=a+int(h*beat*SR);n=int(0.05*SR);hh=0.04*rng.standard_normal(n)*env(n,0.001,0.015);b=min(N,a2+n)
            if a2<N: mus[a2:b]+=np.diff(np.concatenate([[0],hh]))[:b-a2]*3
    t+=bar;i+=1
mus=np.convolve(mus,np.ones(6)/6,'same')  # warm it
fo=int(2.0*SR); mus[-fo:]*=np.linspace(1,0,fo)
mus/=np.abs(mus).max(); mus*=0.9
# ---- sfx: whoosh before each cut
sfx=np.zeros(N)
shots=json.load(open('edit/shots.json'))
for s in shots[1:]:
    n=int(0.35*SR);tt=np.arange(n)/SR;w=rng.standard_normal(n)
    # band-ish sweep via moving average of varying width
    w=np.convolve(w,np.ones(8)/8,'same')*np.sin(np.pi*tt/tt[-1])**2*0.25
    a=int((s['t0']-0.25)*SR);b=min(N,a+n)
    if a>0: sfx[a:b]+=w[:b-a]
def write(name,x):
    x=np.clip(x,-1,1);w=wave.open(name,'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*32767).astype(np.int16).tobytes());w.close()
write('music.wav',mus);write('sfx.wav',sfx)
