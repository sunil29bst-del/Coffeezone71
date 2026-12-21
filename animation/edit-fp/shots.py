import json,subprocess,os
V="/root/.claude/uploads/0c4fe2a9-9e8c-5af4-be0c-fba75ab24834/bb25c189-223865.mp4"
END=117.5
S=[(0,4.0,'hero'),(4.0,6.4,'vid',11.2,None),(6.4,7.55,'twist'),(7.55,10.05,'french?'),(10.05,14.55,'p1852'),(14.55,17.19,'p1929'),
 (17.19,20.45,'italy'),(20.45,23.7,'half'),(23.7,25.42,'names'),(25.42,27.74,'name','uk'),(27.74,30.38,'name','aunz'),(30.38,32.1,'name','pot'),
 (32.1,33.83,'img','exploded'),(33.83,39.72,'immersion'),(39.72,42.8,'plunge'),(42.8,44.9,'img','parts'),(44.9,48.64,'filters'),
 (48.64,53.9,'vid',11.6,3.4),(53.9,56.3,'recipe'),(56.3,59.8,'dose'),(59.8,62.0,'img','coarse'),(62.0,66.2,'temp'),
 (66.2,69.4,'vid',0.9,2.3),(69.4,73.3,'crust'),(73.3,76.7,'sink'),(76.7,80.9,'vid',7.4,3.0),(80.9,83.1,'vid',11.0,2.2),
 (83.1,85.1,'mistakes'),(85.1,90.2,'m1'),(90.2,94.1,'m2'),(94.1,98.77,'m3'),(98.77,100.7,'vid',13.6,1.9),
 (100.7,104.73,'img','labeled'),(104.73,107.5,'img','steps'),(107.5,END,'anim',14)]
out=[]
for s in S:
    t0,t1,k=s[:3];o=dict(t0=t0,t1=t1,kind=k)
    if k=='vid':
        ss,sd=s[3],s[4]; d=t1-t0; sd=sd or d; f0=round(t0*30); n=round(t1*30)-f0
        vf=f"trim=start={ss}:duration={sd},setpts=(PTS-STARTPTS)*{d/sd:.4f},fps=30,crop=664:1180:28:85,scale=1080:1920:flags=lanczos"
        subprocess.run(["ffmpeg","-v","error","-y","-i",V,"-vf",vf,"-frames:v",str(n),"-start_number",str(f0),"-q:v","3","edit/frames/%05d.jpg"],check=True)
    else: o['arg']=s[3] if len(s)>3 else None
    out.append(o)
json.dump(out,open('edit/shots.json','w'))
print(len(os.listdir('edit/frames')))
