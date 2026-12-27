#!/usr/bin/env python3
"""Batch 2: 3 longs (Archive acts, new commentary text/chapters) + 2 Shorts
(real-motion stitches). Transformative edits, synthetic flag false."""
import json, subprocess
from pathlib import Path
MASTER="/home/hatch/workspace/your_files/cinematic-masterpiece/THE-ARCHIVE-III_4K.mp4"
OUT=Path(__file__).parent
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def esc(t): return t.replace("\\","\\\\").replace(":","\\:").replace("'","\\'")

LONGS=[
 dict(slug="archive-earth",start=90.5,dur=117.5,
  title="Earth, Filmed for Real 🌍 Volcanoes, Falls, Aurora in 4K",
  hook=["EARTH.","FILMED FOR REAL."],
  caps=[(0,"Yosemite, photographed 1898"),(16.5,"Cape Kiwanda, Oregon coast"),(35,"Clepsydra Geyser, Yellowstone"),
        (57,"Lake Bled from above"),(79,"Nepean River, Australia"),(101,"Aurora over Alaska")],
  desc="Two minutes of Earth exactly as cameras saw it. Zero AI, zero CGI.\n\nWaterfalls, geysers, glaciers, aurora — the EARTH act of THE ARCHIVE III, re-edited as a standalone film with new commentary captions and chapters.\n\nChapters:\n00:00 Yosemite 1898\n00:16 Cape Kiwanda\n00:35 Geyser country\n00:57 Lake Bled\n01:19 Nepean River\n01:41 Aurora\n\nFull 10-minute 4K film: https://youtu.be/lHKYdRS0-Q0\n\nFootage credits: public domain, CC0 and CC BY (Aerial Northwest, G. Edward Johnson, Lukas Beck, salomon10, Adam Fish and others via Wikimedia Commons). Full per-shot credits in the full film description.\n\nPast The Limit — space, what-if scenarios, and cosmic scale.\n#4K #Earth #NoAI #Nature #RealFootage",
  tags=["earth","4k","no ai","nature","waterfalls","aurora","real footage","past the limit"]),
 dict(slug="archive-life",start=208.0,dur=112.5,
  title="Life, Filmed for Real 🐧 Penguins, Sharks, Whales in 4K",
  hook=["LIFE.","FILMED FOR REAL."],
  caps=[(0,"Elephants on the savanna"),(18,"Blacktip sharks, real shallows"),(41,"Humpback whales from above"),
        (57.5,"Sea turtle on a real reef"),(80,"Arctic fox in snow"),(101,"Zebras running")],
  desc="Two minutes of life exactly as cameras saw it. Zero AI, zero CGI.\n\nElephants, penguins, sharks, whales, gorillas, zebras — the LIFE act of THE ARCHIVE III, re-edited as a standalone film with new commentary captions and chapters.\n\nChapters:\n00:00 Elephants\n00:18 Sharks\n00:41 Whales\n00:57 Sea turtle\n01:20 Arctic fox\n01:41 Zebras\n\nFull 10-minute 4K film: https://youtu.be/lHKYdRS0-Q0\n\nFootage credits: public domain, CC0 and CC BY (Geoff Gallice, Blagoj Klincharski, Adam Fish and others via Wikimedia Commons). Full per-shot credits in the full film description.\n\nPast The Limit — space, what-if scenarios, and cosmic scale.\n#4K #Wildlife #NoAI #Animals #RealFootage",
  tags=["wildlife","4k","no ai","animals","penguin","whales","real footage","past the limit"]),
 dict(slug="archive-humanity",start=320.5,dur=123.5,
  title="Humanity, Filmed for Real 🚀 Cities, Trains, Rockets in 4K",
  hook=["HUMANITY.","FILMED FOR REAL."],
  caps=[(0,"Migrant Mother, 1936"),(18,"Jacobite steam train, Glenfinnan"),(40,"A horse crosses real desert"),
        (63,"Port of Cork, containers"),(90,"Artemis II launch"),(112,"SLS booster, drone view")],
  desc="Two minutes of humanity exactly as cameras saw it. Zero AI, zero CGI.\n\nBridges, cities, steam trains, rockets — the HUMANITY act of THE ARCHIVE III, re-edited as a standalone film with new commentary captions and chapters.\n\nChapters:\n00:00 Migrant Mother\n00:18 Steam train\n00:40 Desert horse\n01:03 Port of Cork\n01:30 Artemis II\n01:52 SLS booster\n\nFull 10-minute 4K film: https://youtu.be/lHKYdRS0-Q0\n\nFootage credits: public domain, CC0 and CC BY (NASA, Library of Congress, Mohammad Usaid Abbasi, Leitz Cine Wetzlar, FotoCork and others via Wikimedia Commons). Full per-shot credits in the full film description.\n\nPast The Limit — space, what-if scenarios, and cosmic scale.\n#4K #Cities #NoAI #Rockets #RealFootage",
  tags=["humanity","4k","no ai","cities","rockets","nasa","real footage","past the limit"]),
]
SHORTS=[
 dict(slug="cosmos-real",title="Webb filmed this. No AI. 🌌 #Shorts",hook=["WEBB FILMED THIS.","NO AI."],
  segs=[(7.0,5.5,"Cartwheel Galaxy, Webb"),(18.0,6.0,"Horsehead Nebula zoom"),(30.0,5.5,"Circinus Galaxy, real zoom"),
        (41.0,5.5,"NGC 4889 galaxy"),(52.0,5.5,"Milky Way over ALMA")],
  desc="Five real telescope views. Zero AI, zero CGI.\n\nCartwheel Galaxy, Horsehead Nebula, Circinus, NGC 4889, Milky Way over ALMA — real footage from THE ARCHIVE III, re-edited with new commentary.\n\nFull 10-minute 4K film: https://youtu.be/lHKYdRS0-Q0\n\nFootage credits: ESA/Webb, NASA, CSA, STScI (CC BY 4.0); European Space Agency (CC BY 4.0); NASA SVS public domain; HubbleESA (CC BY 3.0); ESO (CC BY 4.0), via Wikimedia Commons. Full credits in the full film description.\n\n#Shorts #NoAI #Webb #Space #RealFootage #PastTheLimit",
  tags=["no ai","webb telescope","space","galaxy","real footage","shorts","past the limit"]),
 dict(slug="earth-real",title="Earth is louder than AI 🌊 #Shorts",hook=["EARTH IS LOUDER","THAN AI."],
  segs=[(97.0,6.0,"Athirappally Falls, India"),(108.5,6.0,"Cape Kiwanda coast"),(120.0,5.5,"Waves after the storm"),
        (131.0,5.5,"Clepsydra Geyser erupting"),(142.0,5.5,"North Head Lighthouse")],
  desc="Five real places, five real cameras. Zero AI, zero CGI.\n\nAthirappally Falls, Cape Kiwanda, storm waves, Clepsydra Geyser, North Head Lighthouse — real footage from THE ARCHIVE III, re-edited with new commentary.\n\nFull 10-minute 4K film: https://youtu.be/lHKYdRS0-Q0\n\nFootage credits: public domain, CC0 and CC BY (Aerial Northwest CC BY 3.0, langmale CC BY 3.0, G. Edward Johnson CC BY 3.0, senapa CC BY 3.0, via Wikimedia Commons). Full credits in the full film description.\n\n#Shorts #NoAI #Earth #Waterfall #RealFootage #PastTheLimit",
  tags=["no ai","earth","waterfall","waves","real footage","shorts","past the limit"]),
]

for s in LONGS:
    pkg=OUT/s["slug"]; pkg.mkdir(parents=True,exist_ok=True)
    draws=[f"drawtext=fontfile={FONT}:text='{esc(line)}':fontsize=96:fontcolor=white:borderw=6:bordercolor=black@0.8:x=(w-text_w)/2:y={130+i*115}:enable='lt(t,3.5)'" for i,line in enumerate(s["hook"])]
    for t,cap in s["caps"]:
        draws.append(f"drawtext=fontfile={FONT}:text='{esc(cap)}':fontsize=52:fontcolor=white:borderw=4:bordercolor=black@0.7:x=70:y=h-150:enable='between(t,{t},{t+5})'")
    vf="scale=1920:1080,fps=30,"+",".join(draws)
    print("building long",s["slug"])
    subprocess.run(["ffmpeg","-y","-v","error","-ss",str(s["start"]),"-t",str(s["dur"]),"-i",MASTER,
      "-vf",vf,"-af","loudnorm=I=-14:TP=-1.5","-c:v","libx264","-preset","veryfast","-crf","19",
      "-c:a","aac","-b:a","160k","-movflags","+faststart",str(pkg/"long.mp4")],check=True)
    # companion short = first 32s vertical (gate package + bonus Short, distinct hook)
    subprocess.run(["ffmpeg","-y","-v","error","-ss",str(s["start"]),"-t","32","-i",MASTER,
       "-vf","crop=1215:2160,scale=1080:1920,fps=30,"+",".join(f"drawtext=fontfile={FONT}:text='{esc(line)}':fontsize=72:fontcolor=white:borderw=5:bordercolor=black@0.8:x=(w-text_w)/2:y={170+i*90}:enable='lt(t,3.2)'" for i,line in enumerate(s["hook"])),
      "-af","loudnorm=I=-14:TP=-1.5","-c:v","libx264","-preset","veryfast","-crf","19",
      "-c:a","aac","-b:a","160k","-movflags","+faststart",str(pkg/"short.mp4")],check=True)
    subprocess.run(["ffmpeg","-y","-v","error","-ss","8","-i",str(pkg/"long.mp4"),"-frames:v","1","-q:v","3",str(pkg/"thumbnail.jpg")],check=True)
    seo=dict(title=s["title"],short_title=s["title"].split("🌍")[0].split("🐧")[0].split("🚀")[0].strip()+" #Shorts",
      description=s["desc"],tags=s["tags"],category_id="28",privacy="public",made_for_kids=False,
      synthetic_media=False,version="v2-real-footage",captions_burned=True,real_motion_footage=True,
      ai_visuals=False,kind="long+short",upload_kinds=["long"],source="THE ARCHIVE III act, standalone re-edit, new commentary/chapters")
    (pkg/"seo.json").write_text(json.dumps(seo,indent=2))
    (pkg/"footage.json").write_text(json.dumps([{"type":"video","start":s["start"],"duration":s["dur"]}],indent=2))
    print(" done",pkg)

for s in SHORTS:
    pkg=OUT/s["slug"]; pkg.mkdir(parents=True,exist_ok=True)
    inputs,fc=[],[] 
    for i,(start,dur,cap) in enumerate(s["segs"]):
        inputs+=["-ss",str(start),"-t",str(dur),"-i",MASTER]
        fc.append(f"[{i}:v]crop=1215:2160,scale=1080:1920,fps=30,setsar=1,drawtext=fontfile={FONT}:text='{esc(cap)}':fontsize=44:fontcolor=white:borderw=3:bordercolor=black@0.7:x=(w-text_w)/2:y=h-260[v{i}];[{i}:a]aresample=48000[a{i}]")
    n=len(s["segs"])
    fc.append("".join(f"[v{i}]" for i in range(n))+f"concat=n={n}:v=1:a=0[vc]")
    fc.append("".join(f"[a{i}]" for i in range(n))+f"concat=n={n}:v=0:a=1[ac]")
    total=sum(d for _,d,_ in s["segs"])
    hook_draws=",".join(f"drawtext=fontfile={FONT}:text='{esc(line)}':fontsize=76:fontcolor=white:borderw=5:bordercolor=black@0.8:x=(w-text_w)/2:y={170+i*95}:enable='lt(t,3.2)'" for i,line in enumerate(s["hook"]))
    fc.append(f"[vc]{hook_draws},drawtext=fontfile={FONT}:text='PAST THE LIMIT':fontsize=40:fontcolor=white@0.9:borderw=3:bordercolor=black@0.7:x=(w-text_w)/2:y=h-120:enable='gt(t,{total-3:.1f})'[vout]")
    fc.append("[ac]loudnorm=I=-14:TP=-1.5[aout]")
    print("building short",s["slug"])
    subprocess.run(["ffmpeg","-y","-v","error",*inputs,"-filter_complex",";".join(fc),"-map","[vout]","-map","[aout]",
      "-c:v","libx264","-preset","veryfast","-crf","19","-c:a","aac","-b:a","160k","-movflags","+faststart",str(pkg/"short.mp4")],check=True)
    subprocess.run(["ffmpeg","-y","-v","error","-ss","2","-i",str(pkg/"short.mp4"),"-frames:v","1","-q:v","3",str(pkg/"thumbnail.jpg")],check=True)
    seo=dict(title=s["title"],short_title=s["title"],description=s["desc"],tags=s["tags"],category_id="28",
      privacy="public",made_for_kids=False,synthetic_media=False,version="v2-real-footage",captions_burned=True,
      real_motion_footage=True,ai_visuals=False,kind="shorts-only",source="THE ARCHIVE III real-motion stitch, new hook/commentary")
    (pkg/"seo.json").write_text(json.dumps(seo,indent=2))
    (pkg/"footage.json").write_text(json.dumps([{"type":"video","start":a,"duration":d,"caption":c} for a,d,c in s["segs"]],indent=2))
    print(" done",pkg)
