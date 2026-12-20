import subprocess,numpy as np,sys,json,os
U=sys.argv[1];W,H=640,360;fps=10
raw=subprocess.run(["ffmpeg","-v","error","-i",U,"-vf",f"fps={fps},scale={W}:{H},format=gray","-f","rawvideo","-"],capture_output=True).stdout
fr=np.frombuffer(raw,np.uint8).reshape(-1,H,W)
segs=[];cur=None
for i,f in enumerate(fr):
    m=(f>128)
    if m.sum()<30: key=None
    else: key=m
    if cur is None or (key is None)!=(cur['key'] is None) or (key is not None and (key^cur['key']).sum()>max(200,0.15*key.sum())):
        if cur: cur['end']=i/fps; segs.append(cur)
        cur={'start':i/fps,'key':key,'i':i}
cur['end']=len(fr)/fps;segs.append(cur)
out=[]
for s in segs:
    if s['key'] is None: continue
    mid=int((s['start']+s['end'])/2*fps); img=255-fr[mid]
    p=f"cap/{len(out):03d}.png"
    subprocess.run(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","gray","-s",f"{W}x{H}","-i","-","-vf","scale=1920:-1",p],input=img.tobytes())
    t=subprocess.run(["tesseract",p,"-","--psm","6"],capture_output=True,text=True).stdout.strip().replace("\n"," ")
    out.append(dict(start=s['start'],end=s['end'],text=t))
json.dump(out,open('caps.json','w'),indent=1)
for o in out: print(f"{o['start']:6.1f} {o['end']:6.1f}  {o['text']}")
