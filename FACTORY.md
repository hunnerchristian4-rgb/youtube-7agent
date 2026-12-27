# Content Factory — queue flow (no Hunter taps)

States in `queue.csv`: idea → footage → edit → gate → upload → ledger → live
(or queued-quota when YouTube API daily quota is spent; resets midnight PT).

1. **idea**: row added from `content-slate.md` with title/hook/series.
2. **footage**: real PD/CC clips only (Cinematic Asset Engine cache / Commons /
   NASA / ESA / NOAA). Licence per clip recorded; no AI visuals.
3. **edit**: package dir `factory/<batch>/<slug>/` with long.mp4 and/or
   short.mp4, thumbnail.jpg, seo.json (title, short_title, description with
   credits + chapters, tags, category_id, synthetic_media, version
   v2-real-footage, captions_burned, real_motion_footage, ai_visuals=false,
   kind, optional upload_kinds), footage.json manifest.
   Hook in frame one, commentary captions, loudnorm ≈ -14 LUFS.
4. **gate**: `python3 quality_gate.py <package>` must PASS. Shorts-only
   packages set `"kind":"shorts-only"`. Fail = fix, never bypass.
5. **upload**: copy package + upload.py to Mac, run with Mac env file.
   Pinned channel UCv4lITEbkA1TKXX2uVnTvtw readback before upload, fail loud.
   Synthetic flag = seo.synthetic_media (false real footage+music+text;
   true only TTS/generated visuals). ≤3 uploads/day planned, ~6 hard quota.
   Quota error → state queued-quota, retry after midnight PT, never force.
6. **ledger**: append ledger.csv row (asset, public, URL, UTC), update
   queue.csv state=live + url, commit, push via Mac bundle route, verify head.

Daily rhythm: 12:00 ET Short, 17:00 ET long (2–3×/week), 19:00 ET Short.
GitHub Actions 17:00 UTC builds/reports gate only; uploads are agent-run
from the queue until the builder produces v2 packages end to end.
