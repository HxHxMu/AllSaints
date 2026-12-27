# engine/ — Python pipeline

Entry: `pipeline.py <cmd>` (`-h` lists the commands). Run from the repo root with `.venv/bin/python engine/pipeline.py …`; one-off `python -c` imports need `cd engine` first. Modules are flat (imported by bare name, no package).
- `pipeline.py` CLI + `cmd_poll` · `generate.py` the generate loop (`generate_one`, `backfill_story`) · `publish.py` the daily post and every platform after it (`publish_due`, `publish_episode`, `publish_once`), carousels · `checks.py` evening check · `captions.py` IG caption/hashtags · `costs.py` prices, `cmd_cost` · `cards.py` PIL/ffmpeg primitives for every card and video module · `youtube.py` upload/OAuth, `yt_meta.py` title/description/tags/Spanish (pure), `yt_playlists.py` playlists + covers · `stories.py` nightly card + seasonal Stories, `story_music.py` weekly music card, `o_antiphons.py` (texts in `data/o-antiphons.json`) · `common.py` config, Claude helper (model auto-pick, `USAGE`), state I/O.
- Workflow deps: `maintenance.yml` installs only `requests cryptography`, `poll.yml` adds `anthropic pillow` (no numpy). Keep heavy imports inside functions. Tests: `cd engine && ../.venv/bin/python -m unittest discover -p 'test_*.py'` (offline, platforms stubbed). Never run `poll`/`publish`/`post` locally to test: they act on real Telegram updates and post.

## Flow (every step in detail: `docs/engine/generate.md`)
```
data/calendar.json (Wikidata saints by feast day)
 → research.select_saint    Claude picks 1 of ~12 for the date; config "pins" override; big feasts add "feast_line"
 → research.gather_sources  Wikipedia + up to 4 Catholic references by Wikidata ID (Wikipedia-only → ⚠️, confidence ≤70)
 → script.write_script      JSON beats (brand.json writing.length) + youtube_title, share_cta, website story/patronages/places
 → script.fact_check        second pass vs the same sources; fixes beats/story or "reject"
 → script.translate_es      Haiku → ep.es (never blocks) · books.find → ep.books
 → illustrate.illustrate    Gemini image per beat + a separate cover portrait (also art.jpg, the video's first frame); overrides in art/<ep_id>/
 → tts.synthesize           Gemini TTS "Riko" + whisper timings (ElevenLabs fallback) · music.pick_bed (Luis's beds, levelled)
 → render                   Remotion → video.mp4 + cover.jpg + preview.mp4 → storage.upload (Release ep-YYYY-MM-DD)
 → telegram.send_review     ✅ Approve · 🔁 Redo · ✏️ Edit caption · 🔄 New saint
poll (odd minutes): telegram.process_updates → publish_due
   → instagram Reel → YouTube Short, Facebook, TikTok draft, Threads (each independent, ≤3 retries, never re-posts)
   → shares.run_due → stories.run_due (nightly card, Sunday music Story, seasonal) → check_queue (evening Telegram check)
```

## Reliability rules
- **Record a post the moment the platform accepts it, then do the extras** (permalink lookup, Telegram note, covers, playlists). Anything that fails after that point logs and moves on; it must never send the item back to a state that posts it again. Applies to Reels (`publish_episode`), Shorts (`publish_youtube`), Facebook, `shares.py`, `stories.py`, carousels (`cmd_post` keys on `media_id`). Telegram notes after a success go through `_notify`. Before the daily Reel, `instagram.find_reel` looks for one with the same caption in the last 36 h and records it instead of posting (covers a publish that timed out after Instagram took it, and a run whose state commit never landed; if the check itself fails it posts anyway). Telegram's episode buttons (`EP_BUTTONS`) do nothing once an episode is publishing/published: Undo → Approve would re-post, Redo / New saint would regenerate a live episode.
- **State commits never un-post an episode**: `scripts/commit-state.sh` rebases with `-X theirs` (the job's copy wins), then `scripts/guard_state.py` keeps origin's copy of any episode that is publishing/published there but not in the job's copy (2026-12-27: a redo's stale copy erased a publish record). Change statuses by hand with `pipeline.py set-status <id> review|approved|redo_requested`, never by editing JSON.
- **Approve** works only from an episode's latest review card (`review_message_id`), only in `review`, and never on an ElevenLabs-narrated episode; otherwise Telegram says why.
- **Gemini daily voice quota** (100 requests/day/model): `generate` probes it before spending on Claude/images; when it's gone (`tts.QuotaExhausted`), episodes go back in the queue (attempts unchanged), Telegram ⏸, no ElevenLabs fallback.
- **Voice-only redo**: Telegram 🔁 Redo then `voice` (or `pipeline.py set-status <id> redo_voice`) keeps the script, fact-check, caption and art; only the narration and render are redone. Art is kept in the episode's release as `art-*` (with `ep.art_map`) since 2026-12-27; older episodes are repainted. Retries after `failed` or a dead `generating` run keep the saint too.
- **Approve is confirmed after the commit**: the tap turns the card into "⏳ Saving…"; the poll's *Confirm approvals* step (`confirm-taps`, after Save state) makes it "✅ Approved". A card stuck on ⏳ means the save failed (the run's ⚠️ says so).
- **Weekly key check** (`keys_check.py`, after Monday's token refresh; `pipeline.py keys-check` any time): Anthropic, Gemini voice quota, ElevenLabs, YouTube channel, Telegram; Telegram 🔑 only on problems.
- `common.http` retries network blips: connections that never opened (any method), and errors/5xx for GET/HEAD only. POSTs are never resent.
- Every workflow ends with `scripts/notify-failure.sh` on failure: one Telegram ⚠️ with the run link, not repeated while the job keeps failing (it checks the previous run). Per-post failures still report themselves (❌, ≤3 attempts).
- Missed days are reported, never posted late (a feast-day post a day late is wrong): the evening check says so.
- CTAs live in captions and descriptions only, never in the narration (caption rules: `docs/engine/generate.md`).

## State (`state/`, committed by the bot)
- `checks.json` (date of the last evening check). `config.json` (post_time — change via Telegram `/time`, check_time (default 20:00), story_time (default 20:30), music_story (default "Sun 15:00", "" = off), timezone, youtube_channel, youtube_privacy, support_url, art_source, angles, pins…), `episodes/<id>.json`, `telegram.json`, `ig_token.enc`, `locations.json` (Instagram place IDs, Telegram `/loc`; see `docs/engine/meta.md`).
- Status flow: `generating → review → approved → publishing → published`; side states `redo_requested`, `failed` (≤3 retries, `attempts`).
- Episode extras: `slug` / `es.slug` (the web page address, fixed at publish by `common.assign_slugs`, never changed: a name another episode owns gets `-YYYY`, then `-YYYY-MM-DD`; the site and YouTube links read it); `youtube` {id, url, privacy | attempts, error}; `usage` (Claude tokens per call); `narrator` (`gemini:Riko` or `elevenlabs`); `rejected` (saints the fact-check turned down).
- Fact-check rejects: max 3 saints per date (`MAX_REJECTS`), then the episode fails without auto-retry (`GiveUp`); Telegram `/generate` resets `attempts`. ElevenLabs-narrated episodes get a ⚠️ in the review: free-tier audio isn't licensed for commercial use, redo them.

## Secrets (GitHub → Environments → **Production**; locally `.env`)
`ANTHROPIC_API_KEY`, `GEMINI_API_KEY`, `ELEVENLABS_API_KEY`, `TELEGRAM_BOT_TOKEN`, `IG_ACCESS_TOKEN`, `IG_TOKEN_KEY`, `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`, `FB_PAGE_ID`, `FB_PAGE_TOKEN`, `TT_CLIENT_KEY`, `TT_CLIENT_SECRET`, `TT_TOKEN_KEY`, `TH_APP_ID`, `TH_APP_SECRET`, `TH_TOKEN_KEY`. Optional: `ELEVENLABS_VOICE_ID`, `ANTHROPIC_MODEL`. Dashboard: `DASH_INGEST_KEY` (also in Cloudflare Pages; `pipeline.py dash-key`), `GSC_REFRESH_TOKEN` (`pipeline.py gsc-auth`).

## Workflows
`generate.yml` (daily 09:17 UTC + dispatch), `poll.yml` (odd minutes + extra runs at post time), `maintenance.yml` (weekly IG token refresh, monthly calendar, nightly 10:17 UTC dashboard `metrics`, which on Mondays also sends the weekly Telegram report (`report.py`; preview with `metrics --out work/m.json --report`); tasks `whoami`, `yt-whoami`), `compilation.yml` (monthly compilation, off since 2026-12-01: manual only), `site.yml` (website build check: on pushes touching site/state/brand, and called by poll after a commit that rebuilds the site; a failure sends Telegram ⚠️ — bot pushes use GITHUB_TOKEN, which starts no push workflows, hence the call). `scripts/commit-state.sh` commits state with rebase retries.

## Details (read when relevant)
| Topic | Doc |
|---|---|
| Every generate/poll step in detail; Instagram and Facebook captions | `docs/engine/generate.md` |
| YouTube: OAuth, channel guard (`config.youtube_channel` refuses other channels), playlists, covers, titles | `docs/engine/youtube.md` |
| Facebook Page, Threads, Instagram + FB Stories, carousels, shares | `docs/engine/meta.md` |
| TikTok inbox drafts (Sandbox), tokens | `docs/engine/tiktok.md` |
| Monthly compilation, sung-prayer videos | `docs/engine/compilation.md` |
| Cost, model tiers, dashboard (`metrics.py`; never written to `state/`), backfill-story | `docs/engine/cost-dashboard.md` |
