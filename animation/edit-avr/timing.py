import json,subprocess,numpy as np,re,sys
sys.path.insert(0,'.')
U="/root/.claude/uploads/0c4fe2a9-9e8c-5af4-be0c-fba75ab24834/adaa3b8f-223895.mp4"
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
OC=[(0,["Arabica or Robusta?"]),(1.75,["Almost every cup of coffee in the world","comes from just these two plants."]),(5.75,["And they are more different than you think."]),
(8,["Let's start with Arabica."]),(10,["It was born in the forests of Ethiopia,"]),(12.25,["and today it makes up about","60% of the world's coffee."]),
(15.75,["Arabica loves the mountains."]),(17.5,["It usually grows between","1,000 and 2,000 metres,"]),(20.5,["where the air is cool","and the cherries ripen slowly."]),
(23.75,["That slow ripening builds sugar and flavour."]),(26.75,["That's why Arabica tastes sweet and bright,","with notes of fruit,"],[29.0]),(30,["flowers, chocolate, and caramel."]),
(33.2,["But Arabica is fragile."]),(34.25,["It doesn't like heat, it gets sick easily,","and it gives a smaller harvest."]),(37.5,["Now, meet Robusta."]),
(39.75,["Its real name is Coffea canephora,","and it comes from Central and West Africa."]),(44.25,["And the name says it all."]),(45.5,["It's robust."]),
(46.75,["It grows in hot, low places,","from sea level up to about 800 metres."]),(51.25,["It fights off disease,","and it gives a much bigger harvest."]),
(54.5,["Today, Vietnam is the biggest","Robusta producer in the world,"]),(58,["followed by Brazil, Indonesia, and Uganda."]),(61.25,["Here's Robusta's secret weapon."]),
(63.5,["It has almost double the caffeine of Arabica."]),(66,["Caffeine is bitter,","and it works like a natural pesticide,"]),(69,["so insects leave the plant alone."]),
(71.25,["But it also makes the cup","stronger and more bitter,"]),(74,["with earthy, woody, and nutty flavours."]),(76.75,["You can even see the difference in the beans."]),
(79,["Arabica beans are oval,","with a curvy line down the middle."]),(82.5,["Robusta beans are smaller and rounder,","with a straight line."]),(86,["And here's a fun fact."]),
(87.25,["Arabica is actually a child of Robusta."]),(89.75,["Long ago, in the wild,","Robusta crossed with another coffee plant,"]),(94,["and Arabica was born."]),
(95.75,["So, where do you drink Robusta?"]),(98.25,["In most instant coffee,","and in many Italian espresso blends,"]),(101.75,["where a little Robusta adds","thick crema and a strong kick."]),
(104.75,["So, which one is better?"]),(106.75,["Arabica gives you sweetness and complexity."]),(109.5,["Robusta gives you strength and body."]),
(111.75,["And today, some farmers grow fine Robusta","that tastes really good."]),(115.75,["Arabica or Robusta."]),(117.75,["Which team are you?"]),(124,["Tell me in the comments."]),
(125.5,["Follow Coffee Zone for more coffee stories."]),(128.25,["See you in the next one."])]
def snap(t):
    c=[g for g in gaps if t-0.6<=g[3]<=t+0.35]
    return (c[-1][3]-0.03) if c else t
st=[0]+[snap(o[0]) for o in OC[1:]]+[129.57]
B=[(st[i],st[i+1],OC[i][1])+((OC[i][2],) if len(OC[i])>2 else ()) for i in range(len(OC))]
END=135.5
SPOK={'60%':4,'1,000':3,'2,000':3,'800':4,'1852':8,'1929':6,'30':2,'500':4,'93':4,'96':4,'4':1}
OV={'arabica':4,'robusta':3,'robusta\'s':4,'ethiopia':5,'canephora':4,'coffea':3,'africa':3,'indonesia':5,'uganda':3,'vietnam':3,'brazil':2,'caffeine':2,'pesticide':3,'insects':2,'curvy':2,'oval':2,'rounder':2,'actually':4,'another':3,'espresso':3,'crema':2,'complexity':4,'sweetness':2,'chocolate':3,'caramel':3,'flowers':2,'fragile':2,'easily':3,'harvest':2,'disease':2,'producer':3,'earthy':2,'woody':2,'nutty':2,'flavours':2,'difference':3,'instant':2,'italian':4,'central':2,'level':2,'metres':2,'ripening':3,'ripen':2,'cherries':2,'mountains':2,'usually':4,'percent':2,'forests':2,'world\'s':1,'comments':2,'different':3,'almost':2,'natural':3,'double':2,'robust':2,'coffee':2,'french':1,'press':1,'cafetière':3,'calimani':4,'attilio':4,'italian':4,'australia':4,'zealand':2,'immersion':3,'flavour':2,'evenly':3,'filter':2,'every':2,'millilitres':4,'degrees':2,'minutes':2,'particles':3,'carafe':2,'bodied':2,'texture':2,'bitter':2,'muddy':2,'sludge':1,'force':1,'pushes':2,'grounds':1,'whole':1,'brew':1,'one':1,'the':1,'are':1,'here\'s':1,'it\'s':1,'that\'s':1,'don\'t':1,'stories':2,'zone':1,'more':1,'simple':2,'recipe':3,'style':1,'maker':2,'patented':3,'designer':3,'little':2,'plunger':2,'people':2,'called':1,'sits':1,'traps':1,'oils':1,'lets':1,'feels':1,'heavy':2,'silky':2,'tongue':1,'coarse':1,'sea':1,'salt':1,'boil':1,'timer':2,'stir':1,'crust':1,'scoop':1,'foam':1,'fine':1,'sink':1,'slowly':2,'straight':1,'away':2,'three':1,'common':2,'mistakes':2,'grinding':2,'turns':1,'hard':1,'push':1,'pressing':2,'fast':1,'stirs':1,'leaving':2,'keeps':1,'brewing':2,'gets':1,'pour':1,'cheap':1,'needs':1,'paper':2,'filters':2,'small':1,'jug':1,'big':1,'bold':1,'cup':1,'follow':2,'see':1,'next':1,'jug':1,'glass':1,'makes':1,'richest':2,'cups':1,'today':2,'let\'s':1,'talk':1,'funny':2,'part':1,'might':1,'fully':2,'first':1,'patent':2,'was':1,'filed':1,'france':1,'but':1,'design':2,'use':1,'by':1,'an':1,'so':1,'bit':1,'and':1,'has':1,'many':2,'names':1,'uk':2,'new':1,'some':1,'just':1,'call':1,'pot':1,'how':1,'does':1,'work':1,'full':1,'water':2,'for':1,'extracts':2,'then':1,'metal':2,'mesh':1,'to':1,'bottom':2,'secret':2,'through':1,'rich':1,'with':1,'on':1,'your':1,'now':1,'my':1,'grams':1,'of':1,'like':1,'off':1,'around':2,'in':1,'start':1,'at':1,'top':1,'wait':1,'few':1,'it':1,'out':1,'into':2,'or':1,'a':1,'is':1,'two':1,'up':1,'that':1,'grind':1,'all':1,'what':1}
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
out[-1]["end"]=END
for o in out:
    if o["text"]=="Which team are you?": o["ws"]=[118.1,118.36,118.56,118.72]; o["speakEnd"]=123.6

json.dump(out,open('edit/caps.json','w'),indent=0)
for o in out: print(f"{o['start']:7.2f} {o['speakEnd']:7.2f}  {o['text']}")
