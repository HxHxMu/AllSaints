# Generate and poll, step by step

The full flow behind the summary in `engine/CLAUDE.md`: what each step reads, decides and writes.

## Flow
```
data/calendar.json (Wikidata: saints by feast day, sitelink count = fame proxy)
 → research.select_saint   Claude picks 1 of ~12 candidates for the date (told which have Catholic references; prefers them)
                           big fixed feasts (data/major-feasts.json, e.g. 12-06 St. Nicholas): prefers a saint with a documented link and the
                           script adds "feast_line", shown in the IG caption and YouTube description (never narrated)
                           config "pins" {"2026-12-17": "<qid>"} skips the pick (viewer requests; the qid may sit on any calendar day; ignored if already used or rejected)
 → research.gather_sources Wikipedia full text + up to 4 Catholic references found by Wikidata ID (CATHOLIC_REFS:
                           Catholic Encyclopedia/New Advent, causesanti.va, Santi e Beati, Nominis, Heiligenlexikon;
                           page text ≤8000 chars each), Wikisource Catholic Encyclopedia title search as fallback.
                           Wikipedia-only → fact-check confidence capped at 70 + ⚠️ in the Telegram review note
 → script.write_script     Claude, JSON beats (hook/who/story…/turn/close), word range from brand.json writing.length (115–130), + youtube_title, share_cta,
                           + website fields: story (600–800 words, 5–8 paragraphs), patronages, places
 → script.fact_check       second Claude pass vs the same cached sources; checks beats + story; returns a script only when
                           beats need fixing, story fixes as find/replace pairs (applied in fact_check); may "reject"
 → script.translate_es     Haiku (common tier="haiku") → ep.es (Spanish name, hook, story, prayer…); failure never blocks
 → books.find              Open Library books whose title names the saint → ep.books (website; /nobooks in Telegram drops them)
 → illustrate.illustrate   Gemini image per beat (brand.json → illustration), plus the cover: a separate portrait of the saint alone from the script's `portrait` line, with `cover_framing` (plain gold top fifth, head in the upper third, so grid crops keep the head); it is also the website icon (art.jpg) and the video's opening frame. A failed portrait falls back to the first beat's art. Overrides from art/<ep_id>/ (`cover.jpg` replaces the portrait)
   (art.collect_candidates / assign_art only when config art_source = "commons")
 → tts.synthesize          Gemini TTS per beat + faster-whisper timings (fallback ElevenLabs), paced, loudnorm −16 LUFS
 → music.pick_bed        Luis's beds from assets/music/, rotated by date (neighbours differ); prepared to work/music/: gentle 2:1 compressor, −15 LUFS at LRA 1 (levelled over time), −1 dBTP oversampled limiter (`BED_*`; cache name hashes the settings)
 → render.build_props/render  Remotion → video.mp4 (1080×1920 h264) + cover.jpg + preview.mp4
 → storage.upload          GitHub Release `ep-YYYY-MM-DD`
 → telegram.send_review    preview + ✅ Approve · 🔁 Redo (note) · ✏️ Edit caption · 🔄 New saint
poll (every 10 min): telegram.process_updates → publish_due
   → instagram.publish_reel → youtube.upload_short + facebook.publish_reel + tiktok.upload_draft + threads.publish_video (each independent; ≤3 retries; never re-posts the Reel)
   → shares.run_due (scheduled link/Reel posts) → stories.run_due (nightly prayer card, weekly music Story from data/music.json: animated art on IG + FB Stories, same video as a YouTube Short; one track a Sunday, a Sunday with another post holds it a week (Lives teasers/reminders share it unless within an hour of the slot); seasonal Stories)
   → check_queue (once a day after 20:00: Telegram if tomorrow is missing/failed/unapproved, the next days are empty, or yesterday never posted)
```

## Captions
Instagram: 5 hashtags max (`#AllHolySaints` + `caption.hashtags_base` + 2 saint tags) and one rotating CTA (`caption.ctas` + the script's `share_cta`). CTAs live in captions/descriptions only, never in the narration. Links aren't clickable in IG captions; the Ko-fi link is in the bio.
Facebook Reels get their own short caption (`build_fb_caption`: hook, name, prayer, AI label, saint page link, 3 hashtags, ≤400 chars, Facebook's caption-quality check); it falls back to the IG caption if building fails.
