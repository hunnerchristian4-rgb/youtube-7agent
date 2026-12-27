# youtube-7agent — $0 7-agent YouTube automation for Past The Limit

**Pinned channel:** Past The Limit — [@PastTheLimit123](https://www.youtube.com/@PastTheLimit123) — channel ID `UCv4lITEbkA1TKXX2uVnTvtw` (in `config.json` and `ledger.csv`). Uploads must read back this exact ID from the OAuth token before anything posts; a display-name match is not proof.

**Niche:** core = space / what-if / cosmic scale (~80%), matching the channel's existing videos (sunlight's 8m20s journey, Moon getting closer, Earth's center, "98% Gone in 7 Days"). LateAgain is an **occasional data series** ("Past the Filing Limit", ~20%), not the core — its RSS feeds live under `occasional_rss` and are not scanned by the default trend agent.

Trend (free RSS, space/what-if) → Script (your Claude/Gemini/ChatGPT/Muse subs; numbers locked, no invented figures) → Footage (real PD/CC archive, Cinematic Asset Engine cache, credits in footage.json) → Edit (ffmpeg beat-grid cuts + synth bed) → Thumbnail (Pillow) → SEO → Manager (ledger.csv, pinned channel ID, fail-loud).

## Run
`python3 pipeline.py run` → output/first-video/{long,short}.mp4, thumbnail.jpg, seo.json, script.json

## Schedule
GitHub Actions daily 12:00 ET package build; long Mon/Wed/Fri/Sun + Short daily target. Manual dispatch defaults dry_run=true.

## Upload blocker (honest)
Channel is pinned. No upload until: (1) OAuth `youtube.upload` secrets `YT_CLIENT_ID`/`YT_CLIENT_SECRET`/`YT_REFRESH_TOKEN` are set, and (2) the token's acting channel is read back and matches `UCv4lITEbkA1TKXX2uVnTvtw` (set `YT_CHANNEL_ID` to enforce the check in `upload_guard`). Default privacy unlisted. Firsties lesson: green run ≠ posted; ledger states planned/uploaded/live/failed/blocked stay distinct, verify URL readback.

## Monetization / reused-content guardrails
YouTube YPP: 1,000 subs + 4,000 watch hrs (or 10M Shorts views/90d). Reused-content policy kills mass-produced templated uploads — every video needs an original script/voiceover (Hunter or Gemini-ear-checked), original analysis, credited archive footage, varied structure. AI disclosure toggle when synthetic voice/visuals. No guaranteed income; the $180k/mo screenshot is unverified. LateAgain episodes keep their guardrails: never "insider trading/corrupt/fined" — late filers are subject to a $200 fee.

## Voice
No TTS on this VM. Record Hunter VO from script.json beats, or Mac `say`/Logic HALOVOX chain, then mux. The existing first-video render is a LateAgain proof cut (music bed, 32s long-form proof, 15s Short) and now sits in the ledger as an occasional-series planned slot on the pinned channel.

## Live status 2026-12-27
OAuth connected as findsapientia@gmail.com, acting channel read back exactly `UCv4lITEbkA1TKXX2uVnTvtw` (Past The Limit). First space/what-if package uploaded **unlisted** (test): long https://youtu.be/_O6i2VuanpA (72s, 1920x1080, synthetic narration disclosed), Short https://youtu.be/qLv0tpSpv3M. Thumbnail set. Ledger rows = uploaded (not live/public until Hunter flips privacy).
Homepage/privacy for OAuth production publishing: `docs/index.html` + `docs/privacy.html` (GitHub Pages). App still Testing until published in Google Cloud Console — refresh token expires ~7 days from 2026-12-27 if not published/re-authorized.
Schedule: GitHub Actions daily 17:00 UTC (~12:00 ET) package build; upload only on manual dispatch dry_run=false (fail-loud secrets + pinned-channel readback in upload.py).

## V2 + automation state 2026-12-27
Hunter rejected v1 pilot as AI slop, approved v2 ("very good, proceed with full public downloads, and effortless automation").
- V2 PUBLIC: long https://youtu.be/boiPzijhn4c (139s, real ESA/NASA/NOAA motion footage, zero AI visuals, burned captions, synthetic narration disclosed, thumbnail set), Short https://youtu.be/4wCu_Ob02U8. Verified readback: channel UCv4lITEbkA1TKXX2uVnTvtw, privacy public. Old v1 _O6i2VuanpA / qLv0tpSpv3M stay unlisted.
- Quality gate: `quality_gate.py <package>` — requires v2 recipe markers (version v2*, captions_burned, real_motion_footage, ai_visuals=false), credits + synthetic disclosure, narration audio, duration floors, real-motion frame-diff check. Calibrated: v2 PASS, v1 BLOCKED.
- Automation: daily 17:00 UTC build + gate report only. Auto-public remains OFF because pipeline.py builder still makes template/stills packages — enabling it would auto-publish slop. Upload = manual dispatch dry_run=false, which now runs the gate first and fails loud. Effortless path: agent builds v2-recipe package per topic (real clips + script + TTS + captions), gate PASS, then upload public — no Hunter taps needed beyond quality approval of new formats.
- Agent specs upgraded to v2 recipe: agents/footage.md, agents/edit.md, agents/script.md. upload.py privacy is env/seo-driven (default unlisted).
