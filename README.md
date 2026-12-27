# youtube-7agent — $0 7-agent YouTube automation
Trend (free RSS) → Script (your Claude/Gemini/ChatGPT/Muse subs, numbers locked) → Footage (real PD/CC archive, Cinematic Asset Engine cache, credits in footage.json) → Edit (ffmpeg beat-grid cuts + synth bed) → Thumbnail (Pillow) → SEO → Manager (ledger.csv, pinned channel ID, fail-loud).
## Run
`python3 pipeline.py run` → output/first-video/{long,short}.mp4, thumbnail.jpg, seo.json, script.json
## Schedule
GitHub Actions daily 12:00 ET package build; long Mon/Wed/Fri/Sun + Short daily target. Manual dispatch defaults dry_run=true.
## Upload blocker (honest)
No upload until: (1) Hunter picks channel, (2) channel_id pinned in config.json + read back from token, (3) OAuth youtube.upload secrets YT_CLIENT_ID/SECRET/REFRESH_TOKEN set. Default privacy unlisted. Firsties lesson: green run ≠ posted; ledger states planned/uploaded/live/failed/blocked distinct, verify URL readback.
## Monetization / reused-content guardrails
YouTube YPP: 1,000 subs + 4,000 watch hrs (or 10M Shorts views/90d). Reused-content policy kills mass-produced templated uploads — every video needs original script/voiceover (Hunter or Gemini-ear-checked), original analysis of his own data, credited archive footage, varied structure. AI disclosure toggle when synthetic voice/visuals. No guaranteed income; $180k/mo screenshot is unverified.
## Voice
No TTS on this VM. Record Hunter VO from script.json beats, or Mac `say`/Logic HALOVOX chain, then mux. Current render = music bed proof, 32s long-form proof cut (script is 8-min structure), 15s Short.
