#!/usr/bin/env python3
import json, os, subprocess
from PIL import Image
BASE=os.path.expanduser("~/workspace/goals/tiktok-ghosty-izi-vid-os-r-currentes")
EP=f"{BASE}/hidden_files/ep11"; OUT=f"{BASE}/files/ghosty-raconte-11-poon-lim.mp4"
W,H,FPS=1080,1920,30; PAUSE=0.12
beats=json.load(open(f"{EP}/voix/beats.json"))
def dur(p): return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",p]))
F=(0,0,1,1); R=(0.3,0,1,1)
shots={
0:[(0,F),(1,F)],
1:[(2,F),(3,F),(4,F)],
2:[(5,F),(6,F),(7,F)],
3:[(8,F),(9,F),(9,R)],
4:[(10,F),(11,F)],
5:[(12,F),(13,R),(14,F),(15,F)],
6:[(16,F),(17,F),(17,R)],
7:[(18,F),(19,F),(20,F)],
8:[(21,F),(5,F)],
9:[(22,F),(23,F),(23,R)],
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
    n=len(beat_shots); weights=[1/n]*n
    for j,((img,box),wgt) in enumerate(zip(beat_shots,weights)):
        d=bd*wgt; frames=max(1,round(d*FPS))
        im=Image.open(f"{EP}/assets/panel{img:02d}.jpg").convert("RGB"); iw,ih=im.size
        crop=im.crop((int(box[0]*iw),int(box[1]*ih),int(box[2]*iw),int(box[3]*ih)))
        src=f"{EP}/segments/src{i:02d}-{j}.jpg"; crop.save(src,quality=92)
        zin=(i+j)%2==0; z0,z1=(1.02,1.09) if zin else (1.09,1.02)
        pan="iw/2-(iw/zoom/2)+14*on/%d"%frames if (i+j)%2==0 else "iw/2-(iw/zoom/2)-14*on/%d"%frames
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
# cover from panel 17 (shark) center crop vertical
im=Image.open(f"{EP}/assets/panel17.jpg").convert("RGB"); w,h=im.size; cw=int(h*9/16)
im.crop(((w-cw)//2,0,(w+cw)//2,h)).resize((1080,1920)).save(f"{EP}/cover-poon-lim.jpg",quality=90)
print("OK",OUT,os.path.getsize(OUT),"durée",round(dur(OUT),2))
