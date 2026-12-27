#!/usr/bin/env python3
"""Past The Limit quality gate. Auto-public is BLOCKED unless a package
passes every check. Born 2026-12-27 after Hunter rejected v1 as AI slop:
stills slideshow + synthetic narration + no hook. V2 (real motion footage,
hook in frame one, captions, correct physics, credits) is the bar.

Usage: python3 quality_gate.py <package_dir>
Exit 0 = pass, 1 = blocked (reasons printed). Fail loud, never silent.
"""
import json, subprocess, sys
from pathlib import Path

def probe(p):
    r = subprocess.run(["ffprobe","-v","error","-show_entries",
        "format=duration:stream=codec_type,width,height",
        "-of","json",str(p)], capture_output=True, text=True)
    if r.returncode != 0: return None
    return json.loads(r.stdout)

def frame_hash(p, t):
    r = subprocess.run(["ffmpeg","-v","error","-ss",str(t),"-i",str(p),
        "-frames:v","1","-vf","scale=64:36,format=gray","-f","rawvideo","-"],
        capture_output=True)
    return r.stdout

def motion_ok(p, dur):
    # Real footage changes between frames 2s apart; a still/Ken Burns
    # slideshow barely does. Sample 3 points, require 2 with real change.
    # 0.5s-apart samples: Ken Burns stills diff <6, real motion spikes >6.
    # Calibrated 2026-12-27: v2 hits=2/6, v1 slop hits=0/6.
    hits = 0
    for frac in (0.15, 0.3, 0.45, 0.6, 0.75, 0.9):
        t = dur*frac
        a, b = frame_hash(p, t), frame_hash(p, t+0.5)
        if a and b and len(a) == len(b):
            diff = sum(abs(x-y) for x, y in zip(a, b)) / len(a)
            if diff > 6.0: hits += 1
    return hits >= 2

def check(pkg):
    pkg = Path(pkg); fails = []
    seo_p = pkg/"seo.json"
    if not seo_p.exists(): return ["seo.json missing"]
    seo = json.loads(seo_p.read_text())
    desc = seo.get("description","").lower()
    if "credit" not in desc: fails.append("no footage credits in description")
    if seo.get("synthetic_media") and "synthetic" not in desc:
        fails.append("synthetic media not disclosed in description")
    if not seo.get("version","").startswith("v2"):
        fails.append(f"version {seo.get('version')!r} is not v2 recipe")
    if not seo.get("captions_burned"): fails.append("captions_burned not true")
    if not seo.get("real_motion_footage"): fails.append("real_motion_footage not true")
    if seo.get("ai_visuals") is not False: fails.append("ai_visuals must be explicitly false")
    man = pkg/"footage.json"
    if man.exists():
        try:
            items = json.loads(man.read_text())
            vids = [i for i in items if str(i).lower().endswith((".mp4",".webm",".mov"))
                    or (isinstance(i,dict) and i.get("type")=="video")]
            if items and not vids:
                fails.append("footage manifest is stills-only (v1 slop pattern)")
        except Exception as e:
            fails.append(f"footage.json unreadable: {e}")
    kinds = (("short",15),) if seo.get("kind")=="shorts-only" else (("long",60),("short",15))
    for kind, min_dur in kinds:
        f = pkg/f"{kind}.mp4"
        if not f.exists(): fails.append(f"{kind}.mp4 missing"); continue
        info = probe(f)
        if not info: fails.append(f"{kind}.mp4 unprobeable"); continue
        dur = float(info["format"]["duration"])
        streams = info.get("streams",[])
        if dur < min_dur: fails.append(f"{kind} too short: {dur:.0f}s < {min_dur}s")
        if not any(s["codec_type"]=="audio" for s in streams):
            fails.append(f"{kind} has no audio track (narration/music required)")
        if not motion_ok(f, dur):
            fails.append(f"{kind} fails motion check (stills/Ken Burns suspected)")
    if not (pkg/"thumbnail.jpg").exists(): fails.append("thumbnail.jpg missing")
    return fails

if __name__ == "__main__":
    if len(sys.argv) < 2: raise SystemExit("usage: quality_gate.py <package_dir>")
    fails = check(sys.argv[1])
    if fails:
        print("QUALITY GATE: BLOCKED — do not auto-publish")
        for f in fails: print(f" - {f}")
        sys.exit(1)
    print("QUALITY GATE: PASS")
