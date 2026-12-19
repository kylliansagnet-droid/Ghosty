#!/usr/bin/env python3
import glob, json, os, subprocess
from PIL import Image
BASE=os.path.expanduser("~/workspace/goals/tiktok-ghosty-izi-vid-os-r-currentes")
EP=f"{BASE}/hidden_files/ep03"; OUT=f"{BASE}/files/ghosty-raconte-03-baleine.mp4"
W,H,FPS=1080,1920,30; PAUSE=0.12
beats=json.load(open(f"{EP}/voix/beats.json"))
assets={}
for f in sorted(glob.glob(f"{EP}/assets/ep03-*.webp")):
    assets[os.path.basename(f).split("-")[1]]=f
assert len(assets)==10, assets
def dur(p): return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",p]))
FULL=(0,0,1,1)
shots={
0:[("01",FULL,True),("01",(0.05,0.25,0.95,0.85),True)],
1:[("02",FULL,True),("03",(0,0,1,0.65),True)],
2:[("03",FULL,False),("04",FULL,True)],
3:[("04",(0.1,0.2,0.95,0.9),True),("05",FULL,True)],
4:[("06",FULL,True),("06",(0.35,0.1,1,0.75),True)],
5:[("05",(0.15,0.05,0.95,0.8),False),("04",(0,0.35,0.9,1),True)],
6:[("07",FULL,True),("07",(0.1,0.3,0.95,0.95),True)],
7:[("08",FULL,True),("08",(0.2,0.25,1,0.9),False)],
8:[("09",FULL,True),("09",(0.25,0.3,1,0.95),True)],
9:[("10",FULL,False)],
}
os.makedirs(f"{EP}/segments",exist_ok=True)
inputs,filters,labels=[],[],[]
for i in range(len(beats)):
    inputs+=["-i",f"{EP}/voix/trim{i:02d}.mp3"]
    filters.append(f"[{i}:a]aresample=48000,apad=pad_dur={PAUSE}[a{i}]"); labels.append(f"[a{i}]")
fc=";".join(filters)+";"+"".join(labels)+f"concat=n={len(beats)}:v=0:a=1,loudnorm=I=-14:TP=-1.5:LRA=11[aout]"
subprocess.run(["ffmpeg","-y","-v","error",*inputs,"-filter_complex",fc,"-map","[aout]",f"{EP}/voix-complete.wav"],check=True)
starts,t=[],0.0
for i in range(len(beats)):
    starts.append(t); t+=dur(f"{EP}/voix/trim{i:02d}.mp3")+PAUSE
total=t; print("durée",round(total,2))
segs=[]
for i,beat_shots in shots.items():
    bd=dur(f"{EP}/voix/trim{i:02d}.mp3")+PAUSE
    weights=[0.45,0.55] if len(beat_shots)==2 else [1.0]
    for j,((img,box,zin),wgt) in enumerate(zip(beat_shots,weights)):
        d=bd*wgt; frames=max(1,round(d*FPS))
        im=Image.open(assets[img]).convert("RGB"); iw,ih=im.size
        crop=im.crop((int(box[0]*iw),int(box[1]*ih),int(box[2]*iw),int(box[3]*ih)))
        src=f"{EP}/segments/src{i:02d}-{j}.jpg"; crop.save(src,quality=92)
        z0,z1=(1.02,1.16) if zin else (1.16,1.02)
        pan="iw/2-(iw/zoom/2)+18*on/%d"%frames if (i+j)%2==0 else "iw/2-(iw/zoom/2)-18*on/%d"%frames
        vf=(f"scale=1620:2880:force_original_aspect_ratio=increase,crop=1620:2880,"
            f"zoompan=z='{z0}+({z1}-{z0})*on/{frames}':x='{pan}':y='ih/2-(ih/zoom/2)':d={frames}:s={W}x{H}:fps={FPS},"
            f"eq=contrast=1.04:saturation=1.06,vignette=PI/5,noise=alls=4:allf=t+u,format=yuv420p")
        seg=f"{EP}/segments/seg{i:02d}-{j}.mp4"
        subprocess.run(["ffmpeg","-y","-v","error","-loop","1","-i",src,"-vf",vf,"-t",f"{d:.3f}","-r",str(FPS),"-c:v","libx264","-preset","medium","-crf","18",seg],check=True)
        segs.append(seg); print(i,j,img,round(d,2))
open(f"{EP}/segments/list.txt","w").write("".join(f"file '{s}'\n" for s in segs))
subprocess.run(["ffmpeg","-y","-v","error","-f","concat","-safe","0","-i",f"{EP}/segments/list.txt","-c","copy",f"{EP}/video-muette.mp4"],check=True)
def ts(x): return f"{int(x//3600)}:{int(x%3600//60):02d}:{x%60:05.2f}"
events=[f"Dialogue: 0,{ts(0)},{ts(total)},Brand,,0,0,0,,GHOSTY RACONTE"]
for i,text in enumerate(beats):
    s=starts[i]; e=s+dur(f"{EP}/voix/trim{i:02d}.mp3")
    words=text.split(); groups=[words[k:k+3] for k in range(0,len(words),3)]
    tc=sum(len(w) for w in words); gt=s
    for g in groups:
        gd=(e-s)*sum(len(w) for w in g)/tc; parts=[]
        for w in g:
            wd=gd*len(w)/sum(len(x) for x in g)
            parts.append(r"{\k%d}%s"%(max(1,round(wd*100)),w.upper()))
        events.append(f"Dialogue: 0,{ts(gt)},{ts(gt+gd)},Sub,,0,0,0,,"+r"{\fad(50,30)}"+"  ".join(parts)); gt+=gd
ass=f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Noto Sans,76,&H0000D7FF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,8,3,2,70,70,400,1
Style: Brand,Noto Sans,38,&H00D8E8FF,&H00D8E8FF,&H00000000,&H64000000,-1,0,0,0,100,100,6,0,1,4,1,8,60,60,84,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""+"\n".join(events)+"\n"
open(f"{EP}/subs.ass","w").write(ass)
subprocess.run(["ffmpeg","-y","-v","error","-i",f"{EP}/video-muette.mp4","-i",f"{EP}/voix-complete.wav","-vf",f"ass={EP}/subs.ass","-map","0:v","-map","1:a","-c:v","libx264","-preset","medium","-crf","20","-c:a","aac","-b:a","160k","-t",f"{total:.3f}","-movflags","+faststart",OUT],check=True)
print("OK",OUT,os.path.getsize(OUT),"durée",round(dur(OUT),2))
