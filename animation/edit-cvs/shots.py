import json,subprocess,os
U="/root/.claude/uploads/0c4fe2a9-9e8c-5af4-be0c-fba75ab24834/"
V1=U+"7bb25853-223009.mp4"; V2=U+"754c96a9-212902.mp4"; V3=U+"6c2d9fed-212460.mp4"
CROP={V1:"crop=388:690:0:83,",V2:"",V3:"crop=405:720:600:0,"}
END=133.0
S=[(0,5.2,'hook'),(5.2,9.4,'vs'),(9.4,12.7,'vid',V1,0.3,None),(12.7,14.9,'img','commbag'),(14.9,19.7,'where'),
 (19.7,22.9,'img','sacks'),(22.9,26.8,'market'),(26.8,33.0,'blend'),(33.0,36.4,'unknown'),(36.4,38.4,'img','roaster'),
 (38.4,40.5,'pan','dark'),(40.5,42.9,'defects'),(42.9,44.9,'same'),(44.9,49.5,'stale'),(49.5,52.2,'sad'),
 (52.2,54.4,'img','specbag'),(54.4,56.4,'img','sca'),(56.4,58.3,'img','cup1'),(58.3,60.4,'img','cup2'),
 (60.4,68.6,'score'),(68.6,71.7,'share'),(71.7,73.7,'vid',V2,0.0,None),(73.7,81.1,'trace'),
 (81.1,82.7,'pan','light'),(82.7,84.2,'img','bowls'),(84.2,86.6,'origin','et'),(86.6,88.8,'origin','br'),(88.8,91.4,'origin','co'),
 (91.4,94.1,'img','roastdate'),(94.1,97.6,'img','hands'),(97.6,101.2,'pay'),(101.2,104.8,'vid',V2,2.3,4.5),
 (104.8,107.0,'img','collage'),(107.0,109.8,'img','commbag'),(109.8,111.6,'img','specbag'),(111.6,113.8,'vid',V1,5.5,None),
 (113.8,115.5,'vid',V3,1.5,None),(115.5,116.7,'tip'),(116.7,119.7,'img','handbag'),(119.7,125.8,'check'),(125.8,END,'anim',14)]
out=[]
for s in S:
    t0,t1,k=s[:3];o=dict(t0=t0,t1=t1,kind=k)
    if k=='vid':
        src,ss,sd=s[3],s[4],s[5]; d=t1-t0; sd=sd or d; f0=round(t0*30); n=round(t1*30)-f0
        vf=f"trim=start={ss}:duration={sd},setpts=(PTS-STARTPTS)*{d/sd:.4f},fps=30,{CROP[src]}scale=1080:1920:flags=lanczos,eq=saturation=1.08"
        subprocess.run(["ffmpeg","-v","error","-y","-i",src,"-vf",vf,"-frames:v",str(n),"-start_number",str(f0),"-q:v","3","edit/frames/%05d.jpg"],check=True)
    else: o['arg']=s[3] if len(s)>3 else None
    out.append(o)
json.dump(out,open('edit/shots.json','w'))
print(len(os.listdir('edit/frames')),"frames")
