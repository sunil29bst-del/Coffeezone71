import json,subprocess,os
U="/root/.claude/uploads/0c4fe2a9-9e8c-5af4-be0c-fba75ab24834/"
B=U+"c66cc751-223349.mp4"; Cc=U+"39679a55-223348.mp4"
END=134.0
S=[ # t0,t1,kind,arg...
 (0,4.7,'anim',0),(4.7,6.1,'img','chemex1'),(6.1,7.7,'vid',B,16.3,None),(7.7,14.0,'peter'),
 (14.0,17.4,'lab'),(17.4,19.3,'flight'),(19.3,24.7,'patents'),(24.7,26.8,'img','filterhands'),
 (26.8,31.1,'anim',4),(31.1,34.0,'anim',5),(34.0,39.6,'p1941'),
 (39.6,44.2,'vid',B,12.4,3.6),(44.2,47.7,'vid',B,9.1,2.9),(47.7,50.8,'vid',B,184.0,None),
 (50.8,58.4,'museum'),(58.4,61.6,'bond'),(61.6,65.6,'vid',B,5.9,3.0),(65.6,67.0,'anim',7),
 (67.0,76.7,'anim',8),(76.7,80.8,'vid',B,44.5,None),(80.8,84.0,'anim',9),(84.0,88.0,'anim',10),
 (88.0,92.6,'vid',B,20.0,None),(92.6,94.2,'vid',B,155.5,None),(94.2,100.0,'vid',B,52.0,None),
 (100.0,103.2,'vid',B,64.5,None),(103.2,106.0,'vid',B,72.0,None),(106.0,109.2,'vid',Cc,1.0,None),
 (109.2,111.4,'vid',B,100.0,None),(111.4,113.8,'vid',B,175.0,None),(113.8,118.4,'vid',B,146.0,None),
 (118.4,121.6,'img','chemex1'),(121.6,125.2,'anim',13),(125.2,END,'anim',14)]
out=[]
for s in S:
    t0,t1,k=s[:3];o=dict(t0=t0,t1=t1,kind=k)
    if k=='vid':
        src,ss,sd=s[3],s[4],s[5]; d=t1-t0; sd=sd or d; f0=round(t0*30); n=round(t1*30)-f0
        vert='Cc' in src or src.endswith('39679a55-223348.mp4')
        vf=f"trim=start={ss}:duration={sd},setpts=(PTS-STARTPTS)*{d/sd:.4f},fps=30,"+("scale=1080:1920" if vert else "crop=608:1080:656:0,scale=1080:1920:flags=lanczos")
        subprocess.run(["ffmpeg","-v","error","-y","-ss",str(max(0,ss-1)),"-i",src,"-vf",vf.replace(f"trim=start={ss}",f"trim=start={ss-max(0,ss-1)}"),"-frames:v",str(n),"-start_number",str(f0),"-q:v","3","edit/frames/%05d.jpg"],check=True)
        o['frames']=True
    else: o['arg']=s[3] if len(s)>3 else None
    out.append(o)
json.dump(out,open('edit/shots.json','w'))
caps=json.load(open('caps.json'))
rep=[("Peter Shloom-bohm","Peter Schlumbohm"),("eighteen ninety-six","1896"),("nineteen thirties","1930s"),("three hundred","300"),
 ("nineteen forty-one","1941"),("nineteen forty- two","1942"),("nineteen fifty-eight","1958"),("sixty grams","60 grams"),("one litre","1 litre"),
 ("forty-five seconds","45 seconds"),("four to five minutes","4 to 5 minutes"),("Coffee Zone seventy-one","Coffeezone71"),("Eighty years","80 years")]
L=[]
for c in caps:
    t=c['text']
    for a,b in rep: t=t.replace(a,b)
    L.append(dict(text=t,start=c['start'],end=c['end'],speakEnd=c['end']-0.1))
L[-1]['end']=END
json.dump(L,open('edit/caps.json','w'),indent=0)
print(len(os.listdir('edit/frames')),"frames")
