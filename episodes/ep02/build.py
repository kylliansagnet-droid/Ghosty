#!/usr/bin/env python3
import glob, math, os, subprocess, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

BASE = os.path.expanduser("~/workspace/goals/tiktok-ghosty-izi-vid-os-r-currentes")
EP = f"{BASE}/hidden_files/ep02"
OUT = f"{BASE}/files/ghosty-raconte-02-wojtek.mp4"
W, H = 1080, 1920
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
assets = sorted(glob.glob(f"{EP}/assets/*.webp"))
A, B, C, D = assets  # caporal, ourson, caisse, bateau
print("assets", assets)

def font(sz): return ImageFont.truetype(BOLD, sz)

def crop_rel(path, box):
    im = Image.open(path).convert("RGB")
    w, h = im.size
    return im.crop((int(box[0]*w), int(box[1]*h), int(box[2]*w), int(box[3]*h)))

def cover(im, w=W, h=H):
    return ImageOps.fit(im, (w, h), Image.LANCZOS)

def save(im, name):
    p = f"{EP}/assets/{name}.jpg"
    cover(im).save(p, quality=90)
    return p

def text_center(d, y, s, sz, fill="white", stroke=6):
    f = font(sz)
    d.text((W/2, y), s, font=f, fill=fill, anchor="ma",
           stroke_width=stroke, stroke_fill="black")

# ---- graphic cards ----
# Map route (stylised), two progress states
def make_map(name, upto):
    im = Image.new("RGB", (W, H), (232, 214, 175))
    d = ImageDraw.Draw(im, "RGBA")
    for i in range(0, W, 90): d.line([(i, 0), (i, H)], fill=(200, 180, 140, 90), width=2)
    for i in range(0, H, 90): d.line([(0, i), (W, i)], fill=(200, 180, 140, 90), width=2)
    pts = [("IRAN", 830, 520), ("IRAK", 690, 700), ("SYRIE", 560, 860),
           ("PALESTINE", 470, 1030), ("ÉGYPTE", 430, 1240), ("ITALIE", 300, 330)]
    text_center(d, 215, "LE VOYAGE DE WOJTEK", 54, fill=(70, 45, 25), stroke=0)
    route = pts[:5]
    for i in range(len(route)-1):
        if i < upto:
            d.line([route[i][1:], route[i+1][1:]], fill=(165, 45, 35), width=12)
    for i, (label, x, y) in enumerate(pts):
        active = i <= upto
        col = (165, 45, 35) if active else (150, 135, 110)
        d.ellipse([x-26, y-26, x+26, y+26], fill=col, outline="white", width=6)
        f = font(52)
        d.text((x+45, y-30), label, font=f, fill=(60, 40, 22) if active else (140, 125, 100))
    if upto >= 4:
        d.line([pts[4][1:], pts[5][1:]], fill=(165, 45, 35), width=12)
        d.ellipse([pts[5][1]-26, pts[5][2]-26, pts[5][1]+26, pts[5][2]+26],
                  fill=(165, 45, 35), outline="white", width=6)
    return save(im, name)

map1 = make_map("g-map1", 2)
map2 = make_map("g-map2", 5)

# Military ID card
def make_id():
    im = Image.new("RGB", (W, H), (58, 66, 48))
    d = ImageDraw.Draw(im, "RGBA")
    d.rounded_rectangle([70, 300, 1010, 1620], 40, fill=(238, 228, 200), outline=(120, 100, 60), width=8)
    text_center(d, 360, "LIVRET MILITAIRE", 66, fill=(70, 55, 30), stroke=0)
    d.line([(140, 470), (940, 470)], fill=(120, 100, 60), width=5)
    photo = cover(crop_rel(A, (0.02, 0.05, 0.66, 0.70)), 400, 560)
    im.paste(photo, (130, 540)); d.rectangle([130, 540, 530, 1100], outline=(90, 75, 45), width=6)
    lines = [("NOM", "WOJTEK"), ("ESPÈCE", "OURS BRUN"), ("GRADE", "SOLDAT"), ("MATRICULE", "3522")]
    y = 560
    for k, v in lines:
        d.text((580, y), k, font=font(40), fill=(130, 110, 70))
        d.text((580, y+52), v, font=font(58), fill=(45, 38, 22))
        y += 150
    d.text((130, 1180), "22e compagnie d'artillerie", font=font(46), fill=(70, 55, 30))
    d.text((130, 1250), "2e corps polonais — 1944", font=font(46), fill=(70, 55, 30))
    # paw stamp
    cx, cy = 790, 1330
    d.ellipse([cx-130, cy-130, cx+130, cy+130], outline=(165, 45, 35, 220), width=10)
    d.ellipse([cx-55, cy-10, cx+55, cy+85], fill=(165, 45, 35, 220))
    for dx, dy in [(-85, -55), (-30, -85), (30, -85), (85, -55)]:
        d.ellipse([cx+dx-26, cy+dy-34, cx+dx+26, cy+dy+34], fill=(165, 45, 35, 220))
    return save(im, "g-livret")
livret = make_id()

# Emblem / corporal chevrons
def make_emblem():
    im = cover(crop_rel(C, (0.0, 0.0, 1.0, 0.55))).filter(ImageFilter.GaussianBlur(6))
    im = Image.blend(im, Image.new("RGB", (W, H), (30, 32, 24)), 0.35)
    d = ImageDraw.Draw(im, "RGBA")
    cx, cy, r = W//2, 820, 400
    bear = cover(crop_rel(A, (0.0, 0.02, 0.72, 0.85)), 2*r, 2*r)
    mask = Image.new("L", (2*r, 2*r), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, 2*r, 2*r], fill=255)
    im.paste(bear, (cx-r, cy-r), mask)
    d.ellipse([cx-r, cy-r, cx+r, cy+r], outline=(212, 175, 55), width=18)
    d.ellipse([cx-r+34, cy-r+34, cx+r-34, cy+r-34], outline="white", width=5)
    # chevrons
    for i in range(2):
        yy = 1310 + i*90
        d.line([(cx-220, yy+70), (cx, yy), (cx+220, yy+70)], fill=(212, 175, 55), width=34)
    text_center(d, 205, "CAPORAL WOJTEK", 74)
    return save(im, "g-embleme")
embleme = make_emblem()

# Statue card
def make_statue():
    im = Image.new("RGB", (W, H), (96, 110, 122))
    d = ImageDraw.Draw(im, "RGBA")
    for i in range(H):
        d.line([(0, i), (W, i)], fill=(96+int(50*i/H), 110+int(45*i/H), 122+int(40*i/H)))
    bear = cover(crop_rel(A, (0.0, 0.03, 0.75, 0.95)), 760, 1150)
    bear = ImageOps.grayscale(bear).convert("RGB")
    bear = Image.blend(bear, Image.new("RGB", bear.size, (70, 78, 84)), 0.35)
    im.paste(bear, (160, 230))
    d.rectangle([110, 1380, 970, 1510], fill=(52, 56, 60), outline=(30, 32, 35), width=6)
    d.rectangle([70, 1510, 1010, 1630], fill=(42, 46, 50), outline=(30, 32, 35), width=6)
    text_center(d, 1415, "WOJTEK", 72, fill=(225, 228, 230), stroke=0)
    return save(im, "g-statue")
statue = make_statue()

# Overlay cards on crops
def overlay(base_path, box, name, lines, y=240):
    im = cover(crop_rel(base_path, box))
    d = ImageDraw.Draw(im, "RGBA")
    d.rectangle([0, y-40, W, y+40+150*len(lines)], fill=(0, 0, 0, 120))
    for i, (s, sz, col) in enumerate(lines):
        text_center(d, y+i*150, s, sz, fill=col)
    return save(im, name)

refus = overlay(D, (0.35, 0.25, 1.0, 0.95), "g-refus",
                [("ANIMAUX", 110, "white"), ("REFUSÉS !", 110, (255, 90, 70))], y=300)
kg = overlay(C, (0.18, 0.42, 0.85, 0.92), "g-45kg",
             [("45 kg", 170, (255, 210, 60))], y=300)
promo = overlay(A, (0.0, 0.0, 0.85, 0.75), "g-promo",
                [("PROMOTION !", 105, (255, 210, 60))], y=250)

# plain crops as shot sources
def crop_save(path, box, name): return save(crop_rel(path, box), name)
shots_src = {
    "a_face": crop_save(A, (0.05, 0.05, 0.72, 0.55), "s-a-face"),
    "a_full": crop_save(A, (0.0, 0.0, 0.92, 1.0), "s-a-full"),
    "a_low": crop_save(A, (0.0, 0.35, 0.95, 1.0), "s-a-low"),
    "a_truck": crop_save(A, (0.35, 0.15, 1.0, 0.85), "s-a-truck"),
    "b_wide": crop_save(B, (0.0, 0.0, 1.0, 1.0), "s-b-wide"),
    "b_camp": crop_save(B, (0.05, 0.38, 1.0, 0.95), "s-b-camp"),
    "b_cub": crop_save(B, (0.18, 0.62, 1.0, 1.0), "s-b-cub"),
    "c_full": crop_save(C, (0.0, 0.05, 1.0, 1.0), "s-c-full"),
    "c_crate": crop_save(C, (0.15, 0.40, 0.90, 0.95), "s-c-crate"),
    "c_soldiers": crop_save(C, (0.45, 0.25, 1.0, 0.80), "s-c-soldiers"),
    "c_abbey": crop_save(C, (0.25, 0.0, 1.0, 0.60), "s-c-abbey"),
    "d_ship": crop_save(D, (0.0, 0.0, 1.0, 1.0), "s-d-ship"),
    "d_bear": crop_save(D, (0.30, 0.35, 1.0, 1.0), "s-d-bear"),
    "d_coast": crop_save(D, (0.35, 0.05, 1.0, 0.70), "s-d-coast"),
    "map1": map1, "map2": map2, "livret": livret, "embleme": embleme,
    "statue": statue, "refus": refus, "kg": kg, "promo": promo,
}

# (start, end, source, zoom_in?)  -- visual changes every ~2-4 s, synced to speech
timeline = [
    (0.00, 2.36, "a_face", True),        # hook: caporal
    (2.36, 4.13, "a_full", True),        # pas une blague
    (4.13, 7.20, "b_wide", True),        # Wojtek, ourson, Iran
    (7.20, 10.47, "b_camp", False),      # 1942, soldats polonais
    (10.47, 14.65, "b_cub", True),       # orphelin, lait, camp
    (14.65, 16.67, "a_low", True),       # copie, marche debout
    (16.67, 20.35, "c_soldiers", False), # suit les soldats, camarade
    (20.35, 22.60, "map1", True),        # voyage Iran Irak Syrie
    (22.60, 24.92, "map2", True),        # Palestine Égypte
    (24.92, 27.50, "d_ship", True),      # 1944 direction Italie
    (27.50, 30.74, "refus", True),       # animaux refusés
    (30.74, 34.20, "livret", True),      # enrôlé soldat
    (34.20, 37.60, "livret", False),     # livret + matricule (zoom out, tampon)
    (37.60, 41.20, "c_abbey", False),    # Monte Cassino
    (41.20, 44.68, "kg", True),          # caisses 45 kg
    (44.68, 46.40, "promo", True),       # promotion, caporal
    (46.40, 51.51, "embleme", True),     # emblème officiel
    (51.51, 54.80, "d_coast", False),    # Écosse
    (54.80, 57.56, "d_bear", True),      # zoo d'Édimbourg 1963
    (57.56, 61.57, "statue", True),      # statues
    (61.57, 62.55, "b_cub", True),       # mascotte ?
    (62.55, 63.45, "c_crate", True),     # soldat ?
    (63.45, 64.55, "embleme", True),     # héros ?
    (64.55, 65.90, "a_face", False),     # dis-moi en commentaire
]

segdir = f"{EP}/segments"; os.makedirs(segdir, exist_ok=True)
segs = []
for i, (s, e, src, zin) in enumerate(timeline):
    dur = e - s; frames = max(1, round(dur * 30))
    z0, z1 = (1.0, 1.14) if zin else (1.14, 1.0)
    seg = f"{segdir}/seg{i:02d}.mp4"
    vf = (f"scale=1620:2880,zoompan=z='{z0}+({z1}-{z0})*on/{frames}':"
          f"x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s=1080x1920:fps=30,"
          f"fade=t=in:st=0:d=0.08,format=yuv420p")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", shots_src[src],
                    "-vf", vf, "-t", f"{dur:.3f}", "-r", "30", "-c:v", "libx264",
                    "-preset", "medium", "-crf", "19", seg], check=True)
    segs.append(seg)
    print(i, src, round(dur, 2))

with open(f"{segdir}/list.txt", "w") as f:
    for s in segs: f.write(f"file '{s}'\n")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
                "-i", f"{segdir}/list.txt", "-c", "copy", f"{EP}/video-muette.mp4"], check=True)

# ---- subtitles (ASS), word groups synced to sentence anchors ----
sentences = [
    (0.00, 2.13, "Un ours est devenu caporal dans une armée."),
    (2.36, 3.71, "Et ce n'est pas une blague !"),
    (4.13, 10.47, "Il s'appelle Wojtek, un ourson brun syrien recueilli en Iran en 1942 par des soldats polonais."),
    (10.47, 14.05, "Orphelin, il est nourri au lait concentré, et il grandit au milieu du camp."),
    (14.65, 19.83, "Très vite, Wojtek copie tout le monde : il marche debout, il suit les soldats partout, comme un vrai camarade."),
    (20.35, 24.35, "Il voyage avec eux, d'Iran en Irak, en Syrie, en Palestine, puis en Égypte."),
    (24.92, 27.05, "En 1944, direction l'Italie."),
    (27.50, 30.26, "Problème : les bateaux britanniques refusent les animaux !"),
    (30.74, 37.03, "Alors les Polonais trouvent la solution : ils l'enrôlent officiellement comme soldat, avec livret militaire et numéro de matricule !"),
    (37.60, 44.17, "À Monte Cassino, selon ses compagnons, Wojtek transporte des caisses de munitions de 45 kilos, sans jamais en lâcher une."),
    (44.68, 45.15, "Résultat : promotion !"),
    (45.48, 51.51, "Wojtek devient caporal, et un ours portant un obus devient l'emblème officiel de sa compagnie."),
    (52.08, 56.94, "Après la guerre, il part en Écosse, puis il vit au zoo d'Édimbourg jusqu'en 1963."),
    (57.56, 61.15, "Aujourd'hui encore, des statues racontent son histoire, de l'Écosse à l'Italie."),
    (61.57, 64.14, "Alors, mascotte, soldat, ou héros ?"),
    (64.55, 65.36, "Dis-moi en commentaire !"),
]
def ts(t):
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"

events = []
events.append(f"Dialogue: 0,{ts(0)},{ts(65.9)},Brand,,0,0,0,,GHOSTY RACONTE")
for s, e, text in sentences:
    words = text.split()
    groups = [words[i:i+3] for i in range(0, len(words), 3)]
    total = sum(len(g) for g in groups); t = s
    for g in groups:
        d = (e - s) * len(g) / total
        txt = " ".join(g).upper()
        events.append(f"Dialogue: 0,{ts(t)},{ts(t+d)},Sub,,0,0,0,,"
                      r"{\fad(60,40)\fscx92\fscy92\t(0,110,\fscx100\fscy100)}" + txt)
        t += d

ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,DejaVu Sans,74,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,7,2,2,60,60,430,1
Style: Brand,DejaVu Sans,40,&H00D8E8FF,&H00D8E8FF,&H00000000,&H64000000,-1,0,0,0,100,100,4,0,1,4,1,8,60,60,90,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(events) + "\n"
open(f"{EP}/subs.ass", "w").write(ass)

subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", f"{EP}/video-muette.mp4",
                "-i", f"{EP}/voix.mp3",
                "-vf", f"ass={EP}/subs.ass",
                "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium",
                "-crf", "22", "-c:a", "aac", "-b:a", "160k", "-shortest",
                "-movflags", "+faststart", OUT], check=True)
print("OK", OUT, os.path.getsize(OUT))
