# Blue Chant II · long-form video (album played twice)

Built 2026-11-29 (all under `work/blue-chant/vol2/`, gitignored; rebuild with the scripts there). 1:50:26, 1920×1080, 24 fps: the album twice, back to back. Not uploaded yet.

**Look:** Meta AI loop of the friar at the double bass (`loop-meta-half.mp4`, 39.8 s, half speed), cover art `art.jpg`. Each track opens with a 4 s lead-in and a title card (numeral, title, saint). Latin large and English below in the open area to the right; one card per stanza.

**Timings:** exact, from Suno's lyric alignment of each clip (`timings.json`; clip ids in the Suno playlist "Blue Chant Vol II"; 08 = `f690ca87`, 10 = `081865ea`). Text from the sheets via `parse_text.py` → `texts.json`.

**Pipeline:** `build.py all` renders one segment per track (crf 18, ~6 GB per pass), `build.py concat` joins them twice + a 14 s credits card. Track X is padded so the album is a whole number of loops (the second pass starts on the same frame). `out/blue-chant-vol2-longform.mp4` is 11.7 GB (too big to upload; make a 6 Mbps re-encode first).

**Choices to know about:**
- 06 *Lauda Sion*: the audio skips stanza 6 (*Sub diversis speciebus*), so no card for it.
- 02 *Splendor*: Luis's fixed take (2026-11-30: reprise of stanzas 1–2 cut, cropped to 4:25.6 with a fade out, same start as the original; old one kept as `bc2/02/audio-full-with-reprise.wav`). The doxology (*Deo Patri sit gloria*, our English) is added as a card.
- 10 *Te Deum*: English is Lasance (1911), 8 cards.
- Open audio issues: Te Deum stray repeat ~5:15 and no Part 3; repeats flagged in 06/07/09 (Luis: ok).

## YouTube draft

**Title (live, set 2026-12-19, video `zU_5PdGzlJw`):** Blue Chant II · 2 Hours of Gregorian Jazz Hymns of the Saints for Prayer, Study and the Quiet Hours
(Same pattern as Vol. I. Was "…Gregorian chant played as jazz", which overstated it: the melodies are new, not the chant.)

**Description:**
> Ten Latin hymns written by saints, sung to new melodies over a Gregorian-jazz band. The album plays twice, so you can leave it on.
>
> Ambrose, Venantius Fortunatus, Thomas Aquinas (one attributed), Hildegard of Bingen, and the Te Deum, attributed to Nicetas of Remesiana. Latin and our English on screen.
>
> Chapters: see below. Part of A.S.† All Saints: the saints the world forgot. Heaven didn't. allholysaints.com
>
> Credits: Latin words by the saints named; texts after Walpole, *Early Latin Hymns* (1922), the *Missale Romanum* (1922), Dreves, *Analecta Hymnica* 50 (1907), Pitra, *Analecta Sacra* VIII (1882); Te Deum after the *Graduale Romanum* (1908). English: All Saints (Te Deum: F. X. Lasance, 1911). New musical settings composed and produced by Luis E. Bonilla for All Saints, made with AI tools (Suno). *Ave generosa* is not Hildegard's own melody.

**Chapters:** from `work/blue-chant/vol2/out/chapters.txt` (use `h:mm:ss` over 1 h; YouTube needs `0:00` first).
