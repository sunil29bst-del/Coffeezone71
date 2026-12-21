import json,subprocess,os,glob
END=135.5
for f in glob.glob('edit/frames/*.jpg'): os.remove(f)
S=[(0,1.75,'hero'),(1.75,5.75,'vidL','c2',1.0,4.0),(5.75,8.0,'diff'),(8.0,10.32,'img','arabica'),(10.32,12.25,'ethiopia'),(12.25,15.98,'pie60'),
(15.98,20.5,'mountain'),(20.5,23.75,'vid','c1',0.4,2.3),(23.75,26.97,'sugar'),(26.97,32.88,'notes'),(32.88,37.5,'fragile'),(37.5,40.04,'img','robusta'),
(40.04,44.54,'canephora'),(44.54,46.91,'robust'),(46.91,51.25,'lowland'),(51.25,54.5,'strong'),(54.5,58.0,'vietnam'),(58.0,61.25,'producers'),
(61.25,63.8,'weapon'),(63.8,66.26,'caffeine'),(66.26,71.36,'pesticide'),(71.36,74.23,'vid','c6',0.2,2.5),(74.23,76.75,'bitter'),
(76.75,79.0,'vidL','c5',1.0,2.25),(79.0,82.5,'beanA'),(82.5,86.26,'beanR'),(86.26,87.25,'fun'),(87.25,95.75,'family'),(95.75,98.25,'where'),
(98.25,101.94,'instant'),(101.94,104.75,'vid','c4',5.4,2.8),(104.75,107.06,'vid','c3',4.0,2.3),(107.06,111.22,'compare'),
(111.22,116.04,'vid','c6',3.1,3.9),(116.04,125.8,'team'),(125.8,END,'anim',14)]
out=[]
for s in S:
    t0,t1,k=s[:3];o=dict(t0=t0,t1=t1,kind=k)
    if k in('vid','vidL'):
        c,ss,sd=s[3:6];d=t1-t0;f0=round(t0*30);n=round(t1*30)-f0
        base=f"trim=start={ss}:duration={sd},setpts=(PTS-STARTPTS)*{d/sd:.4f},fps=30"
        if k=='vid': vf=base+",scale=1080:1920:flags=lanczos"
        else: vf=base+",split[a][b];[a]scale=-2:1920,crop=1080:1920,boxblur=28:2,eq=brightness=-0.12[bg];[b]scale=1080:-2:flags=lanczos[fg];[bg][fg]overlay=0:(H-h)/2-140"
        subprocess.run(["ffmpeg","-v","error","-y","-i",f"clips/{c}.mp4","-filter_complex" if k=='vidL' else "-vf",vf,"-frames:v",str(n),"-start_number",str(f0),"-q:v","3","edit/frames/%05d.jpg"],check=True)
        o['kind']='vid';o['arg']=c
    else: o['arg']=s[3] if len(s)>3 else None
    out.append(o)
json.dump(out,open('edit/shots.json','w'))
print(len(os.listdir('edit/frames')))
