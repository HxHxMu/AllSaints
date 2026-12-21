# Open to-dos (update as they close)

**Luis:** after 2026-12-28 (60-day lock) transfer allholysaints.com from IONOS to Cloudflare Registrar (at-cost renewals, one-click DNSSEC — IONOS can't do DNSSEC with Cloudflare nameservers).
**Keep:** review queue ≥7 days approved.
**Done 2026-11-02:** Bookshop affiliate id 130700 in `state/config.json`; book sections live.
**Deferred:** Sunday digest email: not until there's an audience (Luis, 2026-11-01) — the dashboard says 2 subscribers, and the ~97 monthly Google clicks are the only warm source. Cost report: built (`pipeline.py cost`). (Haiku for `select_saint`: tested, not worth it; see `engine/CLAUDE.md` → Cost.)

**Decided 2026-11-15 (data review):** Spanish channels shelved: the Spanish audio track drew 15 of 9,899 YouTube views and no Spanish-speaking country was in YouTube's top 10. No more hand-dubbed Shorts; the site's /es/ edition and Spanish YouTube titles/descriptions stay. All Holy Miracles waits; TikTok stays; Threads gets no attention. *(Amended 2026-12-20: right for video, wrong for the web — see below.)*

**Done 2026-12-15 (data review):** Lives of the Saints goes quarterly (`cc58246`); Shorts titles carry the feast date so they match feast-day searches (`76b8c7b`); Spanish day pages rewritten to answer the query (`9b871a3`). Instagram Trial Reels cancelled 2026-12-19 — the account is below the follower requirement (`8a7c86f`). Internal links added 2026-12-20 (A–Z index, "Saints like this one", "New to the saints?", footer) — the old "27 unindexed single-saint pages" item rides on this; check coverage once position shows on the dashboard.

**Decided 2026-12-20 (data review, 50 settled Shorts):**
- **The Nov 23 format change half worked.** Stayed-to-watch 53.3% → 49.8% (target >60%, and only 5 of 50 Shorts have ever cleared it — the target looks miscalibrated). Avg viewed 64.0% → 65.0%. But subscribers per 1,000 views 5.04 → 6.29, +25%. Retention didn't move; conversion did.
- **WHO line is now 13–14 words, never under 12** (`brand.json`, `1192e43`). Avg viewed by WHO length is an inverted U: 9–10 words 58.6%, 11–12 65.6%, 13–14 **72.4%**, 15–17 63.8%, 18–23 57.7%. "Under 15 words" had no floor, so it drifted to a mean of 11.3. Dec 27 was redone for an 8-word WHO (`724bf50`); Dec 23 and Dec 26 (11 words) left alone.
- **Reach, not retention, is the YouTube problem.** Median views per Short: Nov w1–w3 703/834/917, Dec w1–w3 368/296/272. Not an accrual artifact — the Oct 29–31 Shorts have the longest to gather views and sit at 37/42/153.
- **Search CTR is a position problem, not a snippet problem.** Top 15 queries: 17 clicks on 169 impressions (10.1%). Everything else: 80 clicks on 28,241 (0.28%). Titles and descriptions already answer the query (`i18n.ts` `dayTitle`/`dayDesc`). Don't count the 28k impressions as an opportunity until position says otherwise.
- **Spanish is alive in search and dead on video.** Spanish pages take 21,194 of 28,410 impressions; the Spanish tail is 18,236 shown for 20 clicks (0.11%) against the English tail's 0.46%. Suspect thin day pages — 1,450 pages built against 54 saints covered. YouTube is still 0% Spanish-speaking.
- **The dashboard shows Google's position** (`84ab663`); `metrics.py` had collected it since 2026-11-05 and nothing rendered it.

**Next review ~2027-01-18:** three weeks of 13–14-word WHO lines (first episode 2026-12-28) against the 25 new-format Shorts at a mean of 11.3. One variable moves, so this comparison is cleaner than the Nov 23 one. Also then: has the Spanish tail's position improved, and is the long tail worth keeping? Revisit All Holy Miracles.
