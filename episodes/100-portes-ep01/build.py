#!/usr/bin/env python3
import json, os, subprocess
from PIL import Image
BASE=os.path.expanduser("~/workspace/goals/tiktok-ghosty-izi-vid-os-r-currentes")
EP=f"{BASE}/hidden_files/100portes-ep01"; OUT=f"{BASE}/files/ghosty-100-portes-ep01.mp4"
W,H,FPS=1080,1920,30; PAUSE=0.14; CARD=2.4
beats=json.load(open(f"{EP}/voix/beats.json"))
def dur(p): return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",p]))
shots={0:[6],1:[1,0],2:[0,2],3:[2,3,4],4:[1,5],5:[5,6,7],6:[8,9,10],7:[11,10]}
os.makedirs(f"{EP}/segments",exist_ok=True)
inputs,filters,labels=[],[],[]
for i in range(len(beats)):
    inputs+=[ "-i",f"{EP}/voix/trim{i:02d}.mp3"]
    filters.append(f"[{i}:a]aresample=48000,apad=pad_dur={PAUSE}[a{i}]"); labels.append(f"[a{i}]")
fc=";".join(filters)+";"+"".join(labels)+f"concat=n={len(beats)}:v=0:a=1,apad=pad_dur={CARD},loudnorm=I=-14:TP=-1.5:LRA=11[aout]"
subprocess.run(["ffmpeg","-y","-v","error",*inputs,"-filter_complex",fc,"-map","[aout]",f"{EP}/voix-complete.wav"],check=True)
starts,t=[],0.0
for i in range(len(beats)):
    starts.append(t); t+=dur(f"{EP}/voix/trim{i:02d}.mp3")+PAUSE
voice_end=t; total=t+CARD; print("voix",round(voice_end,2),"total",round(total,2))
segs=[]
VEO=f"{EP}/assets/veo-hook.mp4"
for i,ps in shots.items():
    bd=dur(f"{EP}/voix/trim{i:02d}.mp3")+PAUSE
    if i==1 and os.path.exists(VEO):
        continue  # couvert par le clip Veo d'accroche (beats 0+1)
    if i==0 and os.path.exists(VEO):
        bd=bd+dur(f"{EP}/voix/trim01.mp3")+PAUSE
        seg=f"{EP}/segments/seg00-veo.mp4"; vd=dur(VEO)
        vf=(f"setpts=PTS*{bd/vd:.4f},scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps={FPS},"
            f"eq=contrast=1.04:saturation=1.06,vignette=PI/5,format=yuv420p")
        subprocess.run(["ffmpeg","-y","-v","error","-i",VEO,"-an","-vf",vf,"-t",f"{bd:.3f}","-r",str(FPS),"-c:v","libx264","-preset","medium","-crf","18",seg],check=True)
        segs.append(seg); print("VEO hook",round(bd,2)); continue
    n=len(ps)
    for j,img in enumerate(ps):
        d=bd/n; frames=max(1,round(d*FPS))
        src=f"{EP}/assets/panel{img:02d}.jpg"
        zin=(i+j)%2==0; z0,z1=(1.02,1.09) if zin else (1.09,1.02)
        pan="iw/2-(iw/zoom/2)+12*on/%d"%frames if zin else "iw/2-(iw/zoom/2)-12*on/%d"%frames
        vf=(f"scale=1620:2880:force_original_aspect_ratio=increase,crop=1620:2880,"
            f"zoompan=z='{z0}+({z1}-{z0})*on/{frames}':x='{pan}':y='ih/2-(ih/zoom/2)':d={frames}:s={W}x{H}:fps={FPS},"
            f"eq=contrast=1.04:saturation=1.06,vignette=PI/5,noise=alls=3:allf=t+u,format=yuv420p")
        seg=f"{EP}/segments/seg{i:02d}-{j}.mp4"
        subprocess.run(["ffmpeg","-y","-v","error","-loop","1","-i",src,"-vf",vf,"-t",f"{d:.3f}","-r",str(FPS),"-c:v","libx264","-preset","medium","-crf","18",seg],check=True)
        segs.append(seg); print(i,j,img,round(d,2))
# end card segment (panel 11 darkened, slow zoom)
frames=round(CARD*FPS)
vf=(f"scale=1620:2880:force_original_aspect_ratio=increase,crop=1620:2880,"
    f"zoompan=z='1.05+0.04*on/{frames}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s={W}x{H}:fps={FPS},"
    f"eq=brightness=-0.18:contrast=1.05,vignette=PI/4,format=yuv420p")
seg=f"{EP}/segments/seg-card.mp4"
subprocess.run(["ffmpeg","-y","-v","error","-loop","1","-i",f"{EP}/assets/panel11.jpg","-vf",vf,"-t",f"{CARD:.3f}","-r",str(FPS),"-c:v","libx264","-preset","medium","-crf","18",seg],check=True)
segs.append(seg)
open(f"{EP}/segments/list.txt","w").write("".join(f"file '{s}'\n" for s in segs))
subprocess.run(["ffmpeg","-y","-v","error","-f","concat","-safe","0","-i",f"{EP}/segments/list.txt","-c","copy",f"{EP}/video-muette.mp4"],check=True)
def ts(x): return f"{int(x//3600)}:{int(x%3600//60):02d}:{x%60:05.2f}"
events=[f"Dialogue: 0,{ts(0)},{ts(voice_end)},Brand,,0,0,0,,GHOSTY : 100 PORTES",
        f"Dialogue: 0,{ts(0)},{ts(voice_end)},Counter,,0,0,0,,PORTE 1/100",
        f"Dialogue: 0,{ts(voice_end)},{ts(total)},Card,,0,0,0,,{{\\fad(200,100)}}PORTE 2\\NDEMAIN 17H00"]
for i,text in enumerate(beats):
    s=starts[i]; e=s+dur(f"{EP}/voix/trim{i:02d}.mp3")
    words=text.replace("«","").replace("»","").split(); groups=[words[k:k+3] for k in range(0,len(words),3)]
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
Style: Sub,Noto Sans,74,&H0000D7FF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,8,3,2,70,70,400,1
Style: Brand,Noto Sans,40,&H00D8E8FF,&H00D8E8FF,&H00000000,&H64000000,-1,0,0,0,100,100,6,0,1,4,1,8,60,60,84,1
Style: Counter,Noto Sans,54,&H0000FF7F,&H0000FF7F,&H00000000,&H64000000,-1,0,0,0,100,100,2,0,1,5,2,8,60,60,150,1
Style: Card,Noto Sans,110,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,-1,0,0,0,100,100,4,0,1,8,3,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""+"\n".join(events)+"\n"
open(f"{EP}/subs.ass","w").write(ass)
subprocess.run(["ffmpeg","-y","-v","error","-i",f"{EP}/video-muette.mp4","-i",f"{EP}/voix-complete.wav","-vf",f"ass={EP}/subs.ass","-map","0:v","-map","1:a","-c:v","libx264","-preset","medium","-crf","20","-c:a","aac","-b:a","160k","-t",f"{total:.3f}","-movflags","+faststart",OUT],check=True)
im=Image.open(f"{EP}/assets/panel06.jpg").convert("RGB"); w,h=im.size; cw=int(h*9/16)
im.crop(((w-cw)//2,0,(w+cw)//2,h)).resize((1080,1920)).save(f"{EP}/cover.jpg",quality=90)
print("OK",OUT,os.path.getsize(OUT),"durée",round(dur(OUT),2),"veo",os.path.exists(VEO))
