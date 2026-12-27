#!/usr/bin/env python3
import json, subprocess, textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT=Path(__file__).parent
OUT=ROOT/"output/past-limit-first"; OUT.mkdir(parents=True,exist_ok=True)
CACHE=Path.home()/"workspace/cinematic-asset-engine/cache"
manifest=json.loads((CACHE/"manifest.json").read_text())["assets"]
byfile={a["file"]:a for a in manifest}
segments=[
 ("wikimedia-8fbfd6330aaa.jpg","WHAT IF EARTH STOPPED SPINNING?","Right now, the ground under you is moving. At the equator, Earth rotates at about 1,670 kilometers per hour."),
 ("wikimedia-104654c7ed5c.jpg","SECOND 1: INERTIA WINS","If the planet suddenly stopped, you would not. Neither would the oceans, or the air. Everything loose would keep moving east."),
 ("wikimedia-4829761a1a12.jpg","THE AIR BECOMES A WALL","The atmosphere would surge across the surface at hundreds of kilometers per hour near the equator. Forests, cities, and coastlines would be scoured."),
 ("wikimedia-8b10b26b42e4.jpg","OCEANS LEAVE THEIR BASINS","Seawater would pile toward the eastern edges of continents, then slosh back in tsunamis far beyond anything in recorded history."),
 ("wikimedia-a8af9deba197.jpg","ONE SIDE FACES THE SUN","With rotation gone, a solar day would stretch toward a year. One hemisphere would bake for months. The other would freeze in darkness."),
 ("wikimedia-172b6a7910c8.jpg","THE MAGNETIC SHIELD FADES","Earth's magnetic field is tied to motion deep inside the planet. Disturb that system, and over time more solar radiation could reach the surface."),
 ("wikimedia-856504485e66.jpg","LIFE RETREATS TO THE EDGE","The safest places might be near the poles, or along the moving terminator line between day and night, where temperatures stay survivable."),
 ("wikimedia-f88703282f63.jpg","PAST THE LIMIT","Earth does not need to stop forever to end our world. One sudden second is enough. Next: what if the Moon disappeared tonight?"),
]
font_paths=["/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf","/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
def font(sz):
    for p in font_paths:
        try: return ImageFont.truetype(p,sz)
        except: pass
    return ImageFont.load_default()
cards=[]
for i,(fn,title,vo) in enumerate(segments):
    im=Image.open(CACHE/fn).convert("RGB")
    # center crop 16:9, resize
    w,h=im.size; target=16/9
    if w/h>target:
        nw=int(h*target); x=(w-nw)//2; im=im.crop((x,0,x+nw,h))
    else:
        nh=int(w/target); y=(h-nh)//2; im=im.crop((0,y,w,y+nh))
    im=im.resize((1920,1080))
    d=ImageDraw.Draw(im,"RGBA"); d.rectangle([0,760,1920,1080],fill=(0,0,0,185))
    d.text((70,800),title,font=font(64),fill=(255,210,0))
    y=890
    for line in textwrap.wrap(vo,72):
        d.text((70,y),line,font=font(36),fill=(255,255,255)); y+=44
    p=OUT/f"card{i}.jpg"; im.save(p,quality=90); cards.append(p)
    # vertical short card first 3
    if i<3:
        v=Image.open(CACHE/fn).convert("RGB"); w,h=v.size; target=9/16
        if w/h>target:
            nw=int(h*target); x=(w-nw)//2; v=v.crop((x,0,x+nw,h))
        else:
            nh=int(w/target); y0=(h-nh)//2; v=v.crop((0,y0,w,y0+nh))
        v=v.resize((1080,1920)); d=ImageDraw.Draw(v,"RGBA"); d.rectangle([0,1350,1080,1920],fill=(0,0,0,190))
        yy=1400
        for line in textwrap.wrap(title,22):
            d.text((50,yy),line,font=font(58),fill=(255,210,0)); yy+=70
        v.save(OUT/f"short{i}.jpg",quality=90)
# thumbnail
im=Image.open(cards[0]); d=ImageDraw.Draw(im,"RGBA"); d.rectangle([0,620,1920,1080],fill=(0,0,0,200))
d.text((60,650),"EARTH STOPS",font=font(130),fill=(255,255,255)); d.text((60,800),"SPINNING",font=font(130),fill=(255,210,0))
im.save(OUT/"thumbnail.jpg",quality=92)
def render(cards,out,w,h,secs):
    parts=[]
    for i,img in enumerate(cards):
        p=f"/tmp/ptl_{out.stem}_{i}.mp4"
        subprocess.run(["ffmpeg","-y","-loop","1","-i",str(img),"-vf",f"scale={w*2}:{h*2},zoompan=z='min(zoom+0.0007,1.10)':d={secs*24}:s={w}x{h}:fps=24,format=yuv420p","-t",str(secs),"-c:v","libx264","-preset","veryfast",p],check=True,capture_output=True)
        parts.append(p)
    lst=f"/tmp/ptl_{out.stem}.txt"; Path(lst).write_text("".join(f"file '{p}'\n" for p in parts))
    dur=secs*len(cards)
    subprocess.run(["ffmpeg","-y","-f","concat","-safe","0","-i",lst,"-f","lavfi","-i",f"sine=frequency=82:duration={dur}","-f","lavfi","-i",f"sine=frequency=123:duration={dur}","-filter_complex","[1][2]amix=inputs=2,volume=0.05[a]","-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-shortest",str(out)],check=True,capture_output=True)
render(cards,OUT/"long_silent.mp4",1920,1080,9)
render([OUT/f"short{i}.jpg" for i in range(3)],OUT/"short.mp4",1080,1920,5)
credits=[]
for fn,_,_ in segments:
    a=byfile.get(fn,{})
    credits.append(f"{a.get('title',fn)} — {a.get('creator','')[:120]} — {a.get('license','')} — {a.get('landing_page','')}")
seo={"title":"What If Earth Stopped Spinning? | Past The Limit",
"description":"At the equator, Earth rotates at about 1,670 km/h. What happens in the first second if it suddenly stops — and what happens over the months after?\n\nMinute by minute: inertia, atmosphere, oceans, endless day and night, and where life could survive.\n\nThis is a hypothetical scenario using real physics and archive imagery. Synthetic narration.\n\nChapters:\n00:00 Earth stops\n00:09 Inertia wins\n00:18 The air becomes a wall\n00:27 Oceans leave their basins\n00:36 One side faces the Sun\n00:45 The magnetic shield\n00:54 Life retreats\n01:03 Past the limit\n\nImage credits (public domain / CC, via Wikimedia Commons & NASA):\n"+"\n".join(credits)+"\n\nPast The Limit — space, what-if scenarios, and cosmic scale.",
"tags":["what if earth stopped spinning","earth rotation","space","what if","astronomy","physics","earth","cosmic scale","Past The Limit"],
"short_title":"What if Earth stopped spinning? #shorts",
"category_id":"27","privacy":"unlisted","made_for_kids":False,"synthetic_media":True}
(OUT/"seo.json").write_text(json.dumps(seo,indent=2))
script={"topic":seo["title"],"series":"core","segments":[{"title":t,"vo":v,"image":f} for f,t,v in segments],"credits":credits}
(OUT/"script.json").write_text(json.dumps(script,indent=2))
(OUT/"vo.txt").write_text(" ".join(v for _,_,v in segments))
print(OUT)
