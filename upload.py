#!/usr/bin/env python3
"""Upload to pinned Past The Limit channel. Fail loud on mismatch. Secrets from env file, never printed."""
import json, os, sys, urllib.request, urllib.parse
from pathlib import Path
PINNED="UCv4lITEbkA1TKXX2uVnTvtw"
def load_env(p):
    for line in Path(p).read_text().splitlines():
        if "=" in line and not line.startswith("#"):
            k,v=line.split("=",1); os.environ.setdefault(k.strip(),v.strip().strip('"').strip("'"))
def req(url, data=None, headers=None, method=None):
    r=urllib.request.Request(url,data=data,headers=headers or {},method=method)
    with urllib.request.urlopen(r,timeout=120) as resp:
        return resp.status, dict(resp.headers), resp.read()
def main():
    pkg=Path(sys.argv[1]); env=sys.argv[2] if len(sys.argv)>2 else str(Path.home()/"youtube-7agent/.env.youtube")
    load_env(env)
    for k in ["YT_CLIENT_ID","YT_CLIENT_SECRET","YT_REFRESH_TOKEN"]:
        if not os.environ.get(k): raise SystemExit(f"BLOCKED missing {k}")
    data=urllib.parse.urlencode({"client_id":os.environ["YT_CLIENT_ID"],"client_secret":os.environ["YT_CLIENT_SECRET"],"refresh_token":os.environ["YT_REFRESH_TOKEN"],"grant_type":"refresh_token"}).encode()
    _,_,body=req("https://oauth2.googleapis.com/token",data,{"Content-Type":"application/x-www-form-urlencoded"})
    tok=json.loads(body)["access_token"]; H={"Authorization":f"Bearer {tok}"}
    _,_,body=req("https://www.googleapis.com/youtube/v3/channels?part=snippet&mine=true",headers=H)
    items=json.loads(body).get("items",[])
    if not items: raise SystemExit("BLOCKED no channel for token")
    acting=items[0]["id"]; title=items[0]["snippet"]["title"]
    print(f"acting_channel={acting} title={title}")
    if acting!=PINNED: raise SystemExit(f"BLOCKED mismatch acting {acting} != pinned {PINNED}, nothing uploaded")
    seo=json.loads((pkg/"seo.json").read_text())
    results={}
    kinds=seo.get("upload_kinds",["long","short"])
    for kind,fn,tkey in [k for k in [("long","long.mp4","title"),("short","short.mp4","short_title")] if k[0] in kinds]:
        f=pkg/fn
        if not f.exists(): print(f"skip {kind} missing"); continue
        meta={"snippet":{"title":seo[tkey][:100],"description":seo["description"][:4900],"tags":seo["tags"],"categoryId":seo.get("category_id","27")},
              "status":{"privacyStatus":os.environ.get("YT_PRIVACY",seo.get("privacy","unlisted")),"selfDeclaredMadeForKids":False,"containsSyntheticMedia":bool(seo.get("synthetic_media",True)),"embeddable":True,"publicStatsViewable":True}}
        _,headers,_=req("https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
            json.dumps(meta).encode(),{**H,"Content-Type":"application/json","X-Upload-Content-Length":str(f.stat().st_size),"X-Upload-Content-Type":"video/mp4"},"POST")
        loc=headers.get("Location") or headers.get("location")
        if not loc: raise SystemExit(f"FAIL {kind} no resumable location")
        _,_,body=req(loc,f.read_bytes(),{"Content-Type":"video/mp4"},"PUT")
        vid=json.loads(body)["id"]; url=f"https://youtu.be/{vid}"
        print(f"uploaded {kind} {url} {meta['status']['privacyStatus']}")
        results[kind]={"video_id":vid,"url":url,"privacy":meta["status"]["privacyStatus"]}
        if kind=="long" and (pkg/"thumbnail.jpg").exists():
            try:
                req(f"https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId={vid}",(pkg/"thumbnail.jpg").read_bytes(),{**H,"Content-Type":"image/jpeg"},"POST")
                print("thumbnail set")
            except Exception as e: print(f"WARN thumbnail failed (channel may need verification): {e}")
    # verify readback
    for kind,r in results.items():
        _,_,body=req(f"https://www.googleapis.com/youtube/v3/videos?part=snippet,status&id={r['video_id']}",headers=H)
        it=json.loads(body)["items"][0]
        print(f"verify {kind} channel={it['snippet']['channelId']} privacy={it['status']['privacyStatus']} title={it['snippet']['title']}")
        r["verified_channel"]=it["snippet"]["channelId"]; r["verified_privacy"]=it["status"]["privacyStatus"]
    (pkg/"upload_result.json").write_text(json.dumps(results,indent=2))
    print(json.dumps(results))
if __name__=="__main__": main()
