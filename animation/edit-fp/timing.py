import json,subprocess,numpy as np,re,sys
sys.path.insert(0,'.')
U="/root/.claude/uploads/0c4fe2a9-9e8c-5af4-be0c-fba75ab24834/4abc8606-223864.mp4"
raw=subprocess.run(["ffmpeg","-v","error","-i",U,"-ac","1","-ar","16000","-f","s16le","-"],capture_output=True).stdout
a=np.frombuffer(raw,np.int16).astype(np.float32)/32768
hop=160; n=len(a)//hop; rms=np.sqrt(np.mean(a[:n*hop].reshape(n,hop)**2,1))+1e-9
db=np.convolve(20*np.log10(rms),np.ones(3)/3,'same')
# silence gaps (>=0.15 s below -38 dB)
sil=db<-38; gaps=[];i=0
while i<n:
    if sil[i]:
        j=i
        while j<n and sil[j]: j+=1
        if j-i>=15: gaps.append(((i+j)/200,(j-i)/100,i/100,j/100))
        i=j
    else: i+=1
B=[ # (start,end, [lines])
(0,6.4,["This simple glass jug makes one of the","richest cups of coffee you can brew.","Today, let's talk about the French press."]),
(6.4,23.7,["Here's the funny part.","The French press might not be fully French.","The first patent for a press-style coffee maker","was filed in France in 1852.","But the design we use today was patented in 1929","by an Italian designer, Attilio Calimani.","So, it's a little bit French,","and a little bit Italian."],[7.6,10.1,12.3,14.6,17.24,20.5,22.3]),
(23.7,32.1,["And it has many names.","In the UK, it's called a cafetière.","In Australia and New Zealand,","it's a coffee plunger.","Some people just call it a press pot."]),
(32.1,42.8,["So, how does it work?","It's called full immersion brewing.","All the coffee sits in the water for the whole brew,","so the flavour extracts evenly.","Then a metal mesh filter","pushes the grounds to the bottom."]),
(42.8,53.9,["And that metal filter is the secret.","A paper filter traps the coffee oils.","Metal lets them through.","That's why French press coffee feels","heavy, rich, and full-bodied,","with a silky texture on your tongue."]),
(53.9,56.3,["Now, my simple recipe."]),
(56.3,59.8,["Use 30 grams of coffee","for 500 millilitres of water."]),
(59.8,62.0,["Grind coarse, like sea salt."]),
(62.0,66.2,["Use water just off the boil,","around 93 to 96 degrees."]),
(66.2,69.4,["Pour all the water in,","and start a timer for 4 minutes."]),
(69.4,73.3,["At 4 minutes, stir the crust on top,","and scoop off the foam."]),
(73.3,76.7,["Then wait a few more minutes,","so the fine particles sink."]),
(76.7,80.9,["Now press slowly,","just to the top of the coffee.","Don't force it."]),
(80.9,83.1,["And pour it all out straight away."]),
(83.1,85.1,["Three common mistakes."]),
(85.1,90.2,["One. Grinding too fine.","The coffee turns muddy and bitter,","and the plunger is hard to push."]),
(90.2,94.1,["Two. Pressing too fast.","That stirs up the sludge."]),
(94.1,100.7,["Three. Leaving coffee in the press.","It keeps brewing, and gets bitter.","Pour it into a cup or a carafe."]),
(100.7,107.5,["The French press is cheap, simple,","and needs no paper filters.","One small jug, and a big, bold cup."]),
(107.5,111.33,["Follow Coffee Zone for more coffee stories.","See you in the next one."]),
]
SPOK={'1852':8,'1929':6,'30':2,'500':4,'93':4,'96':4,'4':1}
OV={'coffee':2,'french':1,'press':1,'cafetière':3,'calimani':4,'attilio':4,'italian':4,'australia':4,'zealand':2,'immersion':3,'flavour':2,'evenly':3,'filter':2,'every':2,'millilitres':4,'degrees':2,'minutes':2,'particles':3,'carafe':2,'bodied':2,'texture':2,'bitter':2,'muddy':2,'sludge':1,'force':1,'pushes':2,'grounds':1,'whole':1,'brew':1,'one':1,'the':1,'are':1,'here\'s':1,'it\'s':1,'that\'s':1,'don\'t':1,'stories':2,'zone':1,'more':1,'simple':2,'recipe':3,'style':1,'maker':2,'patented':3,'designer':3,'little':2,'plunger':2,'people':2,'called':1,'sits':1,'traps':1,'oils':1,'lets':1,'feels':1,'heavy':2,'silky':2,'tongue':1,'coarse':1,'sea':1,'salt':1,'boil':1,'timer':2,'stir':1,'crust':1,'scoop':1,'foam':1,'fine':1,'sink':1,'slowly':2,'straight':1,'away':2,'three':1,'common':2,'mistakes':2,'grinding':2,'turns':1,'hard':1,'push':1,'pressing':2,'fast':1,'stirs':1,'leaving':2,'keeps':1,'brewing':2,'gets':1,'pour':1,'cheap':1,'needs':1,'paper':2,'filters':2,'small':1,'jug':1,'big':1,'bold':1,'cup':1,'follow':2,'see':1,'next':1,'jug':1,'glass':1,'makes':1,'richest':2,'cups':1,'today':2,'let\'s':1,'talk':1,'funny':2,'part':1,'might':1,'fully':2,'first':1,'patent':2,'was':1,'filed':1,'france':1,'but':1,'design':2,'use':1,'by':1,'an':1,'so':1,'bit':1,'and':1,'has':1,'many':2,'names':1,'uk':2,'new':1,'some':1,'just':1,'call':1,'pot':1,'how':1,'does':1,'work':1,'full':1,'water':2,'for':1,'extracts':2,'then':1,'metal':2,'mesh':1,'to':1,'bottom':2,'secret':2,'through':1,'rich':1,'with':1,'on':1,'your':1,'now':1,'my':1,'grams':1,'of':1,'like':1,'off':1,'around':2,'in':1,'start':1,'at':1,'top':1,'wait':1,'few':1,'it':1,'out':1,'into':2,'or':1,'a':1,'is':1,'two':1,'up':1,'that':1,'grind':1,'all':1,'what':1}
def syl(w):
    k=re.sub(r"[^a-z0-9'è]","",w.lower())
    if k in SPOK: return SPOK[k]
    if k in OV: return OV[k]
    v=re.findall(r"[aeiouyè]+",k); s=len(v)
    if k.endswith('e') and s>1: s-=1
    return max(1,s)
def peaks(i0,i1):
    seg=db[i0:i1];pk=[]
    for j in range(1,len(seg)-1):
        if seg[j]>-32 and seg[j]>=seg[j-1] and seg[j]>=seg[j+1] and seg[j]-min(seg[max(0,j-12):j+1].min(),seg[j:j+13].min())>3:
            if pk and j-pk[-1]<8:
                if seg[j]>seg[pk[-1]]: pk[-1]=j
            else: pk.append(j)
    return [(i0+p)/100 for p in pk]
out=[]
for blk in B:
    b0,b1,lines=blk[:3]; OVR=blk[3] if len(blk)>3 else None
    i0,i1=int(b0*100),int(b1*100); sp=np.where(db[i0:i1]>-35)[0]
    on=(i0+sp[0])/100; off=(i0+sp[-1])/100
    S=[sum(syl(w) for w in L.split()) for L in lines]; tot=sum(S)
    # boundaries: snap estimated times to nearest gap within block
    g=[x for x in gaps if on<x[0]<off]
    bounds=[on]; cum=0
    for k in range(len(lines)-1):
        cum+=S[k]; est=on+(off-on)*cum/tot
        cand=[x for x in g if x[0]>bounds[-1]+0.3]
        if cand:
            best=min(cand,key=lambda x:abs(x[0]-est)-0.6*min(x[1],0.6))
            bounds.append(best[3] if abs(best[0]-est)<1.2 else est)
        else: bounds.append(est)
    if OVR: bounds=[on]+OVR
    bounds.append(off)
    for k,L in enumerate(lines):
        s0,s1=bounds[k],bounds[k+1]
        sp2=np.where(db[int(s0*100):int(s1*100)+1]>-35)[0]
        so=s0+sp2[0]/100 if len(sp2) else s0; se=s0+sp2[-1]/100 if len(sp2) else s1
        P=[p for p in peaks(int(so*100),int(se*100)+5)]
        ws=[];c=0;words=L.split();SS=[syl(w) for w in words];tt=sum(SS)
        for j,w in enumerate(words):
            if j==0: ws.append(so)
            elif len(P)>=2: idx=min(len(P)-1,round(c*len(P)/tt)); ws.append(max(ws[-1]+0.08,P[idx]-0.06))
            else: ws.append(so+(se-so)*c/tt)
            c+=SS[j]
        st=b0 if k==0 else s0-0.05
        out.append(dict(text=L,start=round(st,3),end=None,speakEnd=round(se,3),ws=[round(x,3) for x in ws]))
for k in range(len(out)-1): out[k]['end']=round(max(out[k]['speakEnd']+0.05,out[k+1]['start']),3)
out[-1]["end"]=117.5
json.dump(out,open('edit/caps.json','w'),indent=0)
for o in out: print(f"{o['start']:7.2f} {o['speakEnd']:7.2f}  {o['text']}")
