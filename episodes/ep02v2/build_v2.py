#!/usr/bin/env python3
"""Ghosty raconte ep02 V2 — pipeline reproductible (à versionner sur GitHub).
Voix signature par beat (timings exacts), 12 plans cinématographiques cohérents,
sous-titres karaoké mot à mot, zooms/pans alternés, vignette + grain léger.
"""
import glob, json, os, subprocess
from PIL import Image

BASE = os.path.expanduser("~/workspace/goals/tiktok-ghosty-izi-vid-os-r-currentes")
EP = f"{BASE}/hidden_files/ep02v2"
OUT = f"{BASE}/files/ghosty-raconte-02-wojtek-v2.mp4"
W, H, FPS = 1080, 1920, 30
PAUSE = 0.18

beats = json.load(open(f"{EP}/voix/beats.json"))
assets = {}
for f in sorted(glob.glob(f"{EP}/assets/media-generation-v2-*.webp")):
    assets[f.split("v2-")[1][:2]] = f
assert len(assets) == 12, assets

def dur(p):
    return float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", p]))

# beat -> [(image, crop_box_rel, zoom_in)] ; beats longs coupés en 2 plans
FULL = (0, 0, 1, 1)
shots = {
    0: [("01", FULL, True)],
    1: [("02", FULL, True)],
    2: [("01", (0.15, 0.0, 0.95, 0.62), True)],
    3: [("03", FULL, True), ("03", (0.05, 0.0, 0.85, 0.60), False)],
    4: [("04", FULL, False)],
    5: [("05", FULL, True)],
    6: [("06", (0, 0, 1, 0.55), True), ("06", (0, 0.45, 1, 1), False)],
    7: [("07", FULL, True)],
    8: [("08", FULL, False)],
    9: [("02", (0, 0, 1, 0.62), True), ("08", (0.35, 0.05, 1, 0.70), True)],
    10: [("09", FULL, True), ("09", (0.10, 0.35, 0.95, 0.95), True)],
    11: [("09", (0.20, 0.45, 0.90, 0.92), False)],
    12: [("10", FULL, True)],
    13: [("11", FULL, True)],
    14: [("12", FULL, False), ("12", (0.15, 0.05, 0.95, 0.70), True)],
    15: [("12", (0.15, 0.05, 0.95, 0.70), True)],
    16: [("01", (0.10, 0.0, 0.90, 0.65), False)],
}

# ---- audio : beats + pauses, loudnorm ----
os.makedirs(f"{EP}/segments", exist_ok=True)
inputs, filters, labels = [], [], []
for i in range(len(beats)):
    inputs += ["-i", f"{EP}/voix/trim{i:02d}.mp3"]
    filters.append(f"[{i}:a]aresample=48000,apad=pad_dur={PAUSE}[a{i}]")
    labels.append(f"[a{i}]")
fc = ";".join(filters) + ";" + "".join(labels) + \
     f"concat=n={len(beats)}:v=0:a=1,loudnorm=I=-14:TP=-1.5:LRA=11[aout]"
subprocess.run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", fc,
                "-map", "[aout]", f"{EP}/voix-complete.wav"], check=True)

# ---- timings ----
starts, t = [], 0.0
for i in range(len(beats)):
    starts.append(t)
    t += dur(f"{EP}/voix/trim{i:02d}.mp3") + PAUSE
total = t
print("durée totale", round(total, 2))

# ---- segments vidéo ----
segs = []
for i, beat_shots in shots.items():
    beat_dur = dur(f"{EP}/voix/trim{i:02d}.mp3") + PAUSE
    # premier plan un peu plus court pour relancer le rythme
    weights = [0.45, 0.55] if len(beat_shots) == 2 else [1.0]
    for j, ((img, box, zin), wgt) in enumerate(zip(beat_shots, weights)):
        d = beat_dur * wgt
        frames = max(1, round(d * FPS))
        im = Image.open(assets[img]).convert("RGB")
        iw, ih = im.size
        crop = im.crop((int(box[0]*iw), int(box[1]*ih), int(box[2]*iw), int(box[3]*ih)))
        src = f"{EP}/segments/src{i:02d}-{j}.jpg"
        crop.save(src, quality=92)
        z0, z1 = (1.02, 1.16) if zin else (1.16, 1.02)
        # pan horizontal léger alterné
        pan = "iw/2-(iw/zoom/2)+18*on/%d" % frames if (i + j) % 2 == 0 \
            else "iw/2-(iw/zoom/2)-18*on/%d" % frames
        vf = (f"scale=1620:2880:force_original_aspect_ratio=increase,crop=1620:2880,"
              f"zoompan=z='{z0}+({z1}-{z0})*on/{frames}':x='{pan}':"
              f"y='ih/2-(ih/zoom/2)':d={frames}:s={W}x{H}:fps={FPS},"
              f"eq=contrast=1.04:saturation=1.06,vignette=PI/5,"
              f"noise=alls=4:allf=t+u,format=yuv420p")
        seg = f"{EP}/segments/seg{i:02d}-{j}.mp4"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", src,
                        "-vf", vf, "-t", f"{d:.3f}", "-r", str(FPS),
                        "-c:v", "libx264", "-preset", "medium", "-crf", "18", seg],
                       check=True)
        segs.append(seg)
        print(i, j, img, round(d, 2))

with open(f"{EP}/segments/list.txt", "w") as f:
    for s in segs:
        f.write(f"file '{s}'\n")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
                "-i", f"{EP}/segments/list.txt", "-c", "copy",
                f"{EP}/video-muette.mp4"], check=True)

# ---- sous-titres karaoké ----
def ts(x):
    return f"{int(x//3600)}:{int(x%3600//60):02d}:{x%60:05.2f}"

events = [f"Dialogue: 0,{ts(0)},{ts(total)},Brand,,0,0,0,,GHOSTY RACONTE"]
for i, text in enumerate(beats):
    s = starts[i]
    e = s + dur(f"{EP}/voix/trim{i:02d}.mp3")
    words = text.replace("...", "…").split()
    groups = [words[k:k+3] for k in range(0, len(words), 3)]
    total_chars = sum(len(w) for w in words)
    gt = s
    for g in groups:
        gd = (e - s) * sum(len(w) for w in g) / total_chars
        parts = []
        for w in g:
            wd = gd * len(w) / sum(len(x) for x in g)
            parts.append(r"{\k%d}%s" % (max(1, round(wd * 100)), w.upper()))
        events.append(f"Dialogue: 0,{ts(gt)},{ts(gt+gd)},Sub,,0,0,0,,"
                      r"{\fad(50,30)}" + "  ".join(parts))
        gt += gd

ass = f"""[Script Info]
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
""" + "\n".join(events) + "\n"
open(f"{EP}/subs.ass", "w").write(ass)

subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", f"{EP}/video-muette.mp4",
                "-i", f"{EP}/voix-complete.wav",
                "-vf", f"ass={EP}/subs.ass",
                "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium",
                "-crf", "20", "-c:a", "aac", "-b:a", "160k",
                "-t", f"{total:.3f}", "-movflags", "+faststart", OUT], check=True)
print("OK", OUT, os.path.getsize(OUT), "durée", round(dur(OUT), 2))
