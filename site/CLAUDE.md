# site/ — allholysaints.com (Astro 5, static)

Built from the bot's files: `state/episodes/*.json` (published only; `SITE_ALL=1` shows review/approved locally), `state/config.json`, `brand/`, `data/feasts.json`. Cloudflare Pages builds `site/` on every push that touches `site/`, `state/episodes/` or `brand/`. **Read `DESIGN.md` before any visual change** (one red rubric per screen, the rest quiet; no sans-serif, cards, chips or badges); deviations need Luis's approval and a row in `docs/design-decisions.md`.

## Commands (from `site/`)
- `npm run dev` (prebuild steps run first) · `npm run build` · `npm run preview`.
- Preview servers in `.claude/launch.json`: `site` (preview, port 4321), `dash` (dev, port 4330). Pages Functions don't run in `astro dev` (`/api/*` answers 404 there).
- Dashboard locally: `/dash/?src=/__sample.json` (`public/__sample.json`, gitignored; see `docs/site/dashboard.md`).
- `npx tsc --noEmit -p .` reports `KVNamespace`/`PagesFunction` errors in `functions/api/*.ts`: known, no Workers types installed.

## Layout
- `src/pages/` routes; Spanish mirrors under `src/pages/es/` with Spanish slugs (`santos`, `calendario`, `patronos`, `lugares`…). Pages are thin: each renders a `src/components/*View.astro` with `lang`.
- `src/components/` views (`SaintView`, `HomeView`, `CalendarView`, `DayView`, `TopicView`…) and parts (`Poster` = icon + tap-to-play, `EmailBand`, `BookShelf`, `DayNumeral`, `SocialLinks`). `src/layouts/Base.astro`: head, JSON-LD, top bar, footer, the tap counter.
- `src/lib/`: `episodes.ts` (Saint type, loading, dates), `i18n/` (`paths` + UI strings: `en.ts`, `es.ts` must have the same keys), `topics.ts`, `feasts.ts`, `related.ts`, `books.ts`, `feed.ts` (RSS + Pinterest), `socials.ts`.
- `src/styles/global.css` holds the DESIGN.md tokens and `.rubric` / `.rubric.quiet`; component styles are scoped in each `.astro`. Dashboard: `src/pages/dash/index.astro` + `src/scripts/dash.ts` + `src/styles/dash.css`.
- `scripts/*.mjs` run before every build: `check-episodes` (stops on a missing field), `fetch-art`, `fetch-covers`, `share-cards` (og + Pinterest images).
- `functions/api/`: `subscribe` (Beehiiv + Turnstile), `tap` (button counts), `kofi` (webhook), `dash-ingest`, `dash-data` (Cloudflare Access).
- `public/_headers`: CSP and caching. A new outside origin (script, frame, image) must be added there or it is blocked.

## Rules
- Every user-facing string goes in both `src/lib/i18n/en.ts` and `es.ts`, one per line; Spanish pages never fall back to English text. `astro build` doesn't type-check, so run `npx tsc --noEmit -p .` after editing them: a missing or extra Spanish key fails there.
- No third-party scripts or cookies (Cloudflare Web Analytics only). Privacy wording lives in `PRIVACY.md` (rendered at /privacy/).
- New actions get `data-tap="<name>"` and the name added to `ACTIONS` in `functions/api/tap.ts` (and a label in `dash.ts`).
- Check every changed page at 390×844 (main action above the fold) and on desktop, EN and ES.

## Details by topic
`docs/website.md` is the index: `docs/site/{overview,sharing,email,books,search,pinterest,dashboard}.md`.
