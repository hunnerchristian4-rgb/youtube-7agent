#!/usr/bin/env python3
"""Batch 1 factory Shorts: stitch ONLY real-motion (type=video) shots from
THE ARCHIVE III master, non-consecutive, new hook/fact text overlays.
Transformative vs existing contiguous act-cut Shorts. Synthetic flag false:
real footage + music + text only."""
import json, subprocess
from pathlib import Path
MASTER = "/home/hatch/workspace/your_files/cinematic-masterpiece/THE-ARCHIVE-III_4K.mp4"
OUT = Path(__file__).parent
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

SHORTS = [
 dict(slug="life-real", title="No AI. These animals are real. 🐧 #Shorts",
      hook=["NO AI.","THESE ANIMALS","ARE REAL."],
      segs=[(214.5,6.0,"Emperor penguin, Antarctica"),(226.0,5.5,"Blacktip sharks, real shallows"),
            (237.5,5.5,"Dolphin pod from above"),(249.0,5.5,"Humpback whales, aerial"),
            (265.5,5.5,"Sea turtle on a real reef")],
      desc="Five real animals, five real cameras. Zero AI, zero CGI.\n\nEmperor penguin, blacktip sharks, dolphin pod, humpback whales, sea turtle — every frame is real footage from THE ARCHIVE III, re-edited with new commentary.\n\nFull 10-minute 4K film: https://youtu.be/lHKYdRS0-Q0\n\nFootage credits (CC BY, via Wikimedia Commons): penguin — Blagoj Klincharski (CC BY 3.0); sharks/dolphins/whales/turtle — Adam Fish (CC BY 3.0). Full credits in the full film description.\n\n#Shorts #NoAI #Wildlife #Nature #RealFootage #PastTheLimit",
      tags=["no ai","real footage","wildlife","penguin","sharks","whales","nature","shorts","past the limit"]),
 dict(slug="cities-move", title="Cities move. No CGI. 🏙️ #Shorts",
      hook=["CITIES MOVE.","NO CGI."],
      segs=[(327.0,6.0,"London, real timelapse"),(338.5,6.0,"Jacobite steam train, Glenfinnan"),
            (350.0,5.5,"Porto, Dom Luis bridge"),(361.0,5.5,"A horse crosses real desert"),
            (372.0,5.5,"London DLR, real time")],
      desc="Five places, five real cameras. Zero AI, zero CGI.\n\nLondon timelapse, the Jacobite steam train at Glenfinnan, Porto's Dom Luis bridge, a desert horse, the DLR — real footage from THE ARCHIVE III, re-edited with new commentary.\n\nFull 10-minute 4K film: https://youtu.be/lHKYdRS0-Q0\n\nFootage credits (CC BY, via Wikimedia Commons): London — manish ramrakhani (CC BY 3.0); Jacobite train — Mohammad Usaid Abbasi (CC BY 3.0); Porto — Mophidox (CC BY 4.0); desert horse — Leitz Cine Wetzlar (CC BY 3.0); DLR — Philt3r (CC BY 4.0). Full credits in the full film description.\n\n#Shorts #NoAI #Cities #Timelapse #RealFootage #PastTheLimit",
      tags=["no ai","real footage","london","timelapse","cities","train","shorts","past the limit"]),
 dict(slug="sky-free", title="The sky does this for free 🌌 #Shorts",
      hook=["THE SKY DOES","THIS FOR FREE."],
      segs=[(512.5,6.0,"Sunrise, Lake Bled"),(524.0,5.5,"Pacific sunset, real waves"),
            (535.0,5.5,"Aurora over Manitoba spruce"),(546.0,5.5,"Sunrise timelapse, 4K"),
            (562.5,6.0,"Total lunar eclipse, real")],
      desc="Five skies, five real cameras. Zero AI, zero CGI.\n\nLake Bled sunrise, Pacific sunset, Manitoba aurora, a 4K sunrise timelapse, a total lunar eclipse — real footage from THE ARCHIVE III, re-edited with new commentary.\n\nFull 10-minute 4K film: https://youtu.be/lHKYdRS0-Q0\n\nFootage credits (CC BY, via Wikimedia Commons): Lake Bled sunrise — Klemen Smolej (CC BY 3.0); Pacific sunset — senapa (CC BY 3.0); aurora — HachiBoy (CC BY 4.0); sunrise timelapse — idioterna (CC BY 3.0); eclipse — public domain/CC0 (see full film credits).\n\n#Shorts #NoAI #Aurora #Eclipse #Sky #RealFootage #PastTheLimit",
      tags=["no ai","real footage","aurora","eclipse","sunrise","sky","shorts","past the limit"]),
]

def esc(t): return t.replace("\\","\\\\").replace(":","\\:").replace("'","\\'")

for s in SHORTS:
    pkg = OUT/s["slug"]; pkg.mkdir(parents=True, exist_ok=True)
    inputs, fc, t = [], [], 0.0
    for i,(start,dur,cap) in enumerate(s["segs"]):
        inputs += ["-ss",str(start),"-t",str(dur),"-i",MASTER]
        fc.append(f"[{i}:v]crop=1215:2160,scale=1080:1920,fps=30,setsar=1,"
                  f"drawtext=fontfile={FONT}:text='{esc(cap)}':fontsize=44:fontcolor=white:"
                  f"borderw=3:bordercolor=black@0.7:x=(w-text_w)/2:y=h-260[v{i}];"
                  f"[{i}:a]aresample=48000[a{i}]")
    n=len(s["segs"])
    fc.append("".join(f"[v{i}]" for i in range(n))+f"concat=n={n}:v=1:a=0[vc]")
    fc.append("".join(f"[a{i}]" for i in range(n))+f"concat=n={n}:v=0:a=1[ac]")
    total=sum(d for _,d,_ in s["segs"])
    hook_draws=",".join(f"drawtext=fontfile={FONT}:text='{esc(line)}':fontsize=76:fontcolor=white:borderw=5:bordercolor=black@0.8:x=(w-text_w)/2:y={170+i*95}:enable='lt(t,3.2)'" for i,line in enumerate(s["hook"]))
    fc.append(f"[vc]{hook_draws},"
              f"drawtext=fontfile={FONT}:text='PAST THE LIMIT':fontsize=40:fontcolor=white@0.9:"
              f"borderw=3:bordercolor=black@0.7:x=(w-text_w)/2:y=h-120:enable='gt(t,{total-3:.1f})'[vout]")
    fc.append("[ac]loudnorm=I=-14:TP=-1.5[aout]")
    cmd=["ffmpeg","-y","-v","error",*inputs,"-filter_complex",";".join(fc),
         "-map","[vout]","-map","[aout]","-c:v","libx264","-preset","veryfast","-crf","19",
         "-c:a","aac","-b:a","160k","-movflags","+faststart",str(pkg/"short.mp4")]
    print("building",s["slug"],f"{total:.1f}s"); subprocess.run(cmd,check=True)
    subprocess.run(["ffmpeg","-y","-v","error","-ss","2","-i",str(pkg/"short.mp4"),
                    "-frames:v","1","-q:v","3",str(pkg/"thumbnail.jpg")],check=True)
    seo=dict(title=s["title"],short_title=s["title"],description=s["desc"],tags=s["tags"],
             category_id="28",privacy="public",made_for_kids=False,synthetic_media=False,
             version="v2-real-footage",captions_burned=True,real_motion_footage=True,
             ai_visuals=False,kind="shorts-only",
             source="THE ARCHIVE III master, real-motion shots only, new hook/commentary edit")
    (pkg/"seo.json").write_text(json.dumps(seo,indent=2))
    (pkg/"footage.json").write_text(json.dumps(
        [{"type":"video","start":a,"duration":d,"caption":c} for a,d,c in s["segs"]],indent=2))
    print(" done",pkg)
