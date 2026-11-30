# Blue Chant, Volume II · Hymns of the Saints

Draft, 2026-11-14. One long-form music video, like Volume I, not tied to liturgical dates. Each track: Latin **words written by a saint** (or plainly marked "attributed"), in a **new melody** (Suno or Gemini/Lyria, from lyrics + style) over Luis's Gregorian-jazz production. Same standard as the sung prayers: Latin from a named public-domain edition, public-domain English on screen, honest credit.

**Credit wording:** "Words: St. ___ (dates). New musical setting composed and produced by Luis E. Bonilla for All Saints, made with AI tools (Suno / Google Gemini)." Never "traditional chant": these are not the chant melodies.

## Why new melodies (Nov 14)

- Suno refuses uploads of the real chant melodies: 12 of 14 guide tracks flagged "matches an existing recording" (*Alma Redemptoris*, then 01, 03–07, 09, B1–B3, B5); support can't override.
- Gemini (Lyria 3.5) takes the score as an image but doesn't follow it: its *Pange lingua* pitch line matched the score no better than chance (`work/sung/bc2/gemini/05-melody-check.png`). Lyria songs top out ~3 min.
- Real melodies would need a singing synthesizer or a live singer; parked.

The guides and scores stay in `work/sung/bc2/guides/` in case that changes.

## Tracklist

| # | Hymn | Words by | Notes | Status (Nov 18) |
|---|---|---|---|---|
| 01 | *Aeterne rerum conditor* (at cockcrow) | St. Ambrose; Augustine names it as his | Ambrose's original text, not the 1632 Roman revision | **audio** 6:00 (`work/sung/bc2/01/`) |
| 02 | *Splendor paternae gloriae* (morning) | St. Ambrose | | **audio** 4:26 (`bc2/02/`, fixed take of Suno `40989572`, reprise cut) |
| 03 | *Vexilla regis prodeunt* | St. Venantius Fortunatus (569) | | **audio** 5:54 (`bc2/03/`), Amen kept |
| 04 | *Pange lingua gloriosi proelium* | St. Venantius Fortunatus | not Aquinas's *Pange lingua* | **audio** 5:32 (`bc2/04/`) |
| 05 | *Adoro te devote* | **attributed** to St. Thomas Aquinas (debated) | replaces Aquinas's *Pange lingua*, which is already sung prayer 06 | **audio** 5:20 (`bc2/05/`) |
| 06 | *Lauda Sion* | St. Thomas Aquinas | 24 strophes, ~8–9 min: Suno Part 1 + Extend (sheet) | **audio** 6:34 (`bc2/06/`) |
| 07 | *Verbum supernum prodiens* (→ *O salutaris*) | St. Thomas Aquinas | ends with *O salutaris* (st. 5–6) | **audio** 5:05 (`bc2/07/`) |
| 08 | *Ave generosa* | St. Hildegard of Bingen | replaces *O ignis*, which is already sung prayer 09 | **audio** 4:17 (`bc2/08/`) |
| 09 | *Deus creator omnium* (evening) | St. Ambrose; quoted by Augustine, *Confessions* IX.12 | | **audio** 4:35 (`bc2/09/`) |
| 10 | *Te Deum* | attr. St. Nicetas of Remesiana | new melody; Parts 1 + 2 (to *numerari*), no Part 3 | **audio** 5:40 (`bc2/10/`): Part 1 + Part 2, joined 2026-11-28 (Suno take `081865ea`) |

Spare: *Ubi caritas* (attr. St. Paulinus of Aquileia), *O virtus Sapientiae* (Hildegard).

## Per track (sheet `docs/sung-prayers/bc2-NN-slug.md`)

Latin checked against a public-domain edition · PD English (Neale, Chambers, Caswall, Bigg…) or ours, labelled · attribution wording · style prompt + lyrics (≤3 min for Lyria; longer hymns in parts or selected stanzas, said on screen) · phonetic fallback · credit.

Long-form video built (album twice, 1:50): [bc2-longform.md](bc2-longform.md). Per-track clips still to do, as with Volume I.
