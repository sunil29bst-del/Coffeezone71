import json,subprocess,numpy as np,re
U="/root/.claude/uploads/0c4fe2a9-9e8c-5af4-be0c-fba75ab24834/ad7f45ec-223516.mp4"
raw=subprocess.run(["ffmpeg","-v","error","-i",U,"-ac","1","-ar","16000","-f","s16le","-"],capture_output=True).stdout
a=np.frombuffer(raw,np.int16).astype(np.float32)/32768
hop=160; n=len(a)//hop; rms=np.sqrt(np.mean(a[:n*hop].reshape(n,hop)**2,1))+1e-9
db=20*np.log10(rms); db=np.convolve(db,np.ones(3)/3,'same')
OV={'coffeezone71':7,'youtube':2,'q':1,'flavour':2,'specialty':4,'commercial':3,'every':2,'evry':2,'chocolatey':4,'juicy':2,'region':2,'variety':4,'ethiopia':5,'colombia':4,'brazil':2,'farmer\'s':2,'aromas':3,'processed':2,'one':1,'hundred':2,'eighty':2,'coffee':2,'coffees':2,'roasted':2,'machines':2,'months':1,'whole':1,'three':1,'there':1,'tastes':1,'taste':1,'tasters':2,'graders':2,'graded':2,'date':1,'traceable':3,'lighter':2,'fresh':1,'freshness':2,'harvest':2,'convenient':3,'more':1,'store':1,'here\'s':1,'you\'re':1,'they':1,'the':1,'are':1,'gone':1,'zone':1,'stories':2,'origin':3,'defects':2,'batch':1,'same':1,'makes':1,'wheat':1,'oil':1}
def syl(w):
    k=re.sub(r"[^a-z']","",w.lower())
    if k in OV: return OV[k]
    v=re.findall(r"[aeiouy]+",k); s=len(v)
    if k.endswith('e') and not k.endswith(('le','ee')) and s>1: s-=1
    if k.endswith('ed') and not k.endswith(('ted','ded')) and s>1: s-=1
    return max(1,s)
caps=json.load(open('caps.json'))
rep=[("Coffee Zone","Coffeezone"),("one hundred","100"),("eighty points","80 points")]
out=[]
for c in caps:
    t=c['text']
    i0,i1=int(c['start']*100),min(n-1,int(c['end']*100))
    seg=db[i0:i1]
    sp=np.where(seg>-35)[0]
    on=(i0+sp[0])/100 if len(sp) else c['start']; off=(i0+sp[-1])/100 if len(sp) else c['end']
    pk=[j for j in range(1,len(seg)-1) if seg[j]>-32 and seg[j]>=seg[j-1] and seg[j]>=seg[j+1] and seg[j]-min(seg[max(0,j-12):j+1].min(),seg[j:j+13].min())>3]
    # dedupe close peaks (<80ms)
    P=[];
    for j in pk:
        if P and j-P[-1]<8:
            if seg[j]>seg[P[-1]]: P[-1]=j
        else: P.append(j)
    words=t.split(); S=[syl(w) for w in words]; tot=sum(S); cum=0; ws=[]
    for k,w in enumerate(words):
        if k==0: ws.append(on)
        elif len(P)>=2:
            idx=min(len(P)-1,round(cum*len(P)/tot)); ws.append(max(ws[-1]+0.08,(i0+P[idx])/100-0.06))
        else: ws.append(on+(off-on)*cum/tot)
        cum+=S[k]
    for a_,b_ in rep: t=t.replace(a_,b_)
    words2=t.split()
    if len(words2)!=len(words):  # merge timing
        ws=ws[:len(words2)] if len(words2)<len(words) else ws+[ws[-1]]*(len(words2)-len(words))
    out.append(dict(text=t,start=c['start'],end=c['end'],speakEnd=off,ws=[round(x,3) for x in ws],np=len(P),ns=tot))
json.dump(out,open('caps_t.json','w'),indent=0)
for o in out: print(f"{o['start']:6.1f} {o['speakEnd']:6.2f} pk{o['np']:3d} syl{o['ns']:3d} {o['text'][:60]}")
