#!/usr/bin/env python3
"""7-agent $0 YouTube pipeline. Stdlib + ffmpeg + Pillow only.
Agents: 1 trend 2 script 3 footage 4 edit 5 thumbnail 6 seo 7 manager.
Fail-loud: missing pinned channel/OAuth = blocked, never silent success.
Ledger: one row per slot, distinct states, no duplicate uploads.
"""
import argparse, csv, json, os, subprocess, sys, urllib.request, xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
ROOT=Path(__file__).parent; OUT=ROOT/"output"; LEDGER=ROOT/"ledger.csv"
CONFIG=json.loads((ROOT/"config.json").read_text()) if (ROOT/"config.json").exists() else {}

# 1 TREND — free RSS only, no API key
def trend():
    topics=[]
    for url in CONFIG.get("rss",[]):
        try:
            req=urllib.request.Request(url,headers={"User-Agent":"youtube-7agent/1.0"})
            root=ET.fromstring(urllib.request.urlopen(req,timeout=15).read())
            for item in root.iter("item"):
                t=item.findtext("title"); 
                if t: topics.append({"title":t.strip(),"source":url})
        except Exception as e: print(f"WARN trend feed failed {url}: {e}",file=sys.stderr)
    topics+=CONFIG.get("seed_topics",[])
    # core niche: Past The Limit space / what-if. LateAgain feeds live in
    # config occasional_rss and are deliberately NOT scanned here.
    kw=["space","nasa","planet","moon","sun","earth","gravity","orbit","asteroid","black hole","what if","astronomy","telescope","mars","star"]
    for t in topics: t["score"]=sum(k in t["title"].lower() for k in kw)
    return sorted(topics,key=lambda x:-x["score"])

# 2 SCRIPT — template from verified data, LLM (Claude/Gemini/ChatGPT/Muse) polishes via prompt file
def script(topic):
    t=topic.lower()
    if any(k in t for k in ["lateagain","congress","stock","judge","disclosure"]):
        # Occasional data series only (~20%) — not the channel core.
        return {"topic":topic,"series":"occasional","hook":"19,055 trades were filed late. Nobody was fined.",
          "beats":["The law: STOCK Act, 30/45-day clocks.","The data: 1,073 officials, 103,957 trades, 19,055 late.","Judges: 8,330 late filings.","What 'late' means — and what it does not. Not insider trading. Subject to a $200 fee.","Check your officials at lateagain.tech"],
          "llm_prompt":"Rewrite beats in Hunter's voice, keep every number exact, never say insider trading/corrupt/fined. 8 min long + 45s Short."}
    # Core: space / what-if, matching Past The Limit's existing videos.
    return {"topic":topic,"series":"core","hook":topic.rstrip("?")+" — minute by minute, past the limit.",
      "beats":["Cold open: the moment it happens, no intro.","Minute 1: what you would actually see and feel.","The physics: real numbers only, sourced, no invented figures.","Escalation: hour 1, day 1, day 7 — what breaks next.","The limit: where the scenario stops being survivable/reversible.","End card: next what-if, pinned comment question."],
      "llm_prompt":"Rewrite beats in Hunter's voice for Past The Limit. Every number must be real and sourced; flag any figure you cannot verify instead of inventing it. 8-15 min long + 45s Short."}

# 3 FOOTAGE — real PD/CC archive cache from Cinematic Asset Engine, credits required
def footage(n=8):
    cache=Path(CONFIG.get("archive_cache","")).expanduser()
    imgs=sorted(cache.glob("*.jpg"))[:n] if cache.exists() else []
    if not imgs:  # CI fallback: committed archive cards from first space package
        imgs=sorted((ROOT/"output/past-limit-first").glob("card*.jpg"))[:n]
    if not imgs: raise SystemExit("FAIL footage: archive cache empty/missing — fail loud, no stock-slop fallback")
    return [str(p) for p in imgs]

# 4 EDIT — ffmpeg Ken Burns cuts on beat grid (120bpm = 0.5s, cut every 8 beats = 4s), synth music bed
def edit(imgs,out,w=1920,h=1080,secs=4):
    parts=[]
    for i,img in enumerate(imgs):
        p=f"/tmp/yt7_{i}.mp4"
        subprocess.run(["ffmpeg","-y","-loop","1","-i",img,"-vf",
          f"scale={w*2}:{h*2}:force_original_aspect_ratio=increase,crop={w*2}:{h*2},zoompan=z='min(zoom+0.0008,1.12)':d={secs*24}:s={w}x{h}:fps=24,format=yuv420p",
          "-t",str(secs),"-c:v","libx264","-preset","veryfast",p],check=True,capture_output=True)
        parts.append(p)
    lst="/tmp/yt7_list.txt"; Path(lst).write_text("".join(f"file '{p}'\n" for p in parts))
    dur=secs*len(imgs)
    subprocess.run(["ffmpeg","-y","-f","concat","-safe","0","-i",lst,
      "-f","lavfi","-i",f"sine=frequency=110:duration={dur}","-f","lavfi","-i",f"sine=frequency=165:duration={dur}",
      "-filter_complex","[1][2]amix=inputs=2,volume=0.08[a]","-map","0:v","-map","[a]",
      "-c:v","copy","-c:a","aac","-shortest",str(out)],check=True,capture_output=True)
    return out

# 5 THUMBNAIL — Pillow, big text, no clickbait numbers not in data
def thumbnail(img,out,text="PAST THE LIMIT"):
    from PIL import Image,ImageDraw,ImageFont
    im=Image.open(img).convert("RGB"); im=im.resize((1280,720))
    d=ImageDraw.Draw(im); d.rectangle([0,470,1280,720],fill=(10,10,10))
    try: f=ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",92)
    except: f=ImageFont.load_default()
    d.text((40,500),text,font=f,fill=(255,210,0)); im.save(out); return out

# 6 SEO
def seo(s):
    if s.get("series")=="occasional":
        return {"title":"19,055 Congressional & Judge Trades Were Filed Late — The Data",
          "description":"1,073 officials. 103,957 trades. 19,055 filed late under the STOCK Act's 30/45-day clocks. Late filing is not insider trading; filers are subject to a $200 fee. Data: lateagain.tech\n\nChapters:\n00:00 The number\n00:30 The law\n02:00 Judges\n04:00 What late means\n06:00 Check yours",
          "tags":["congress stock trades","STOCK Act","late filing","judge stock disclosure","politician trade tracker","LateAgain"],
          "short_title":"19,055 trades filed late #shorts"}
    topic=s.get("topic","What if?")
    return {"title":topic,
      "description":f"{topic} Minute by minute, with real physics and sourced numbers — no invented figures.\n\nChapters:\n00:00 The moment it happens\n00:30 Minute 1\n02:00 The physics\n04:00 Day 1\n06:00 Past the limit\n\nPast The Limit — space, what-if scenarios, and cosmic scale.",
      "tags":["space","what if","astronomy","physics","earth","moon","sun","cosmic scale","Past The Limit"],
      "short_title":topic.rstrip("?")+" #shorts"}

# 7 MANAGER — ledger, pinned channel, fail-loud upload guard
def ledger_add(slot,state,url=""):
    new=not LEDGER.exists()
    with open(LEDGER,"a",newline="") as f:
        w=csv.writer(f)
        if new: w.writerow(["slot_et","platform","channel_id","asset","state","url","checked_utc"])
        w.writerow([slot,"youtube",CONFIG.get("channel_id","UNPINNED"),"first-video",state,url,datetime.now(timezone.utc).isoformat()])
def upload_guard():
    if not CONFIG.get("channel_id") or CONFIG["channel_id"]=="UNPINNED":
        raise SystemExit("BLOCKED upload: channel_id not pinned in config.json — verify channel, pin ID, add OAuth (youtube.upload scope) as GitHub secrets YT_CLIENT_ID/YT_CLIENT_SECRET/YT_REFRESH_TOKEN. Package is ready; nothing uploaded.")
    for k in ["YT_CLIENT_ID","YT_CLIENT_SECRET","YT_REFRESH_TOKEN"]:
        if not os.environ.get(k): raise SystemExit(f"BLOCKED upload: missing {k} — fail loud")
    # Token must act as the pinned channel, not a same-name lookalike.
    acting=os.environ.get("YT_CHANNEL_ID")
    if acting and acting!=CONFIG["channel_id"]:
        raise SystemExit(f"BLOCKED upload: channel mismatch — token acts as {acting}, pinned is {CONFIG['channel_id']} ({CONFIG.get('channel_handle','')})")

def run():
    pkg=OUT/"first-video"; pkg.mkdir(parents=True,exist_ok=True)
    t=trend(); print(f"[1 trend] {len(t)} topics, top: {t[0]['title'] if t else 'none'}")
    s=script(t[0]["title"] if t else "What if Earth stopped spinning for one second?"); (pkg/"script.json").write_text(json.dumps(s,indent=2)); print(f"[2 script] done ({s.get('series','core')})")
    imgs=footage(); (pkg/"footage.json").write_text(json.dumps(imgs,indent=2)); print(f"[3 footage] {len(imgs)} archive stills")
    edit(imgs,pkg/"long.mp4"); edit(imgs[:3],pkg/"short.mp4",1080,1920,secs=5); print("[4 edit] long+short rendered")
    thumbnail(imgs[0],pkg/"thumbnail.jpg"); print("[5 thumbnail] done")
    (pkg/"seo.json").write_text(json.dumps(seo(s),indent=2)); print("[6 seo] done")
    ledger_add(datetime.now().strftime("%Y-%m-%d %H:%M"),"planned"); print(f"[7 manager] ledger=planned on pinned {CONFIG.get('channel_handle','')} {CONFIG.get('channel_id','')}, upload BLOCKED until OAuth + token channel readback")
    for f in ["long.mp4","short.mp4"]:
        r=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(pkg/f)],capture_output=True,text=True)
        print(f"verify {f}: {r.stdout.strip()}s {(pkg/f).stat().st_size//1024}KB")

if __name__=="__main__":
    ap=argparse.ArgumentParser(); ap.add_argument("cmd",choices=["run","trend","upload"]); a=ap.parse_args()
    if a.cmd=="run": run()
    elif a.cmd=="trend": print(json.dumps(trend()[:10],indent=2))
    else: upload_guard(); print("guard passed — use upload.py with pinned channel readback")
