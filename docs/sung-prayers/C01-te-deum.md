# C01 · Te Deum laudamus — test sheet

**Update 2026-11-28:** the Suno take (new melody) now sings both parts: Part 1 from `55c6003d` (to *Spiritum*, 3:09), Part 2 (*Tu Rex gloriae* … *numerari*, from take B `4163e77a`, syllable-split lyrics because the plain ones were flagged) joined as `081865ea`, 5:40, at `work/sung/bc2/10/audio.wav`. Whisper hears Part 2 at 3:21–4:45, then a stray repeat of the *Tu devicto* strophe at ~5:15, and Part 1 loops *Pleni sunt coeli* around 2:13–2:44. Part 3 (*Salvum fac* …) is not sung: end the track at *numerari* or add it later.

**Test** of the sung-chants idea ([chants.md](chants.md)): does Suno follow the real chant melody? Planned release **Thursday, Dec 31, 2026** (year's end) if the test works. Not committed.

| | |
|---|---|
| Chant | *Te Deum*, solemn tone (*tonus solemnis*), mode 3 |
| Words by | Unknown; **attributed to St. Nicetas of Remesiana** (c. 335–414). Tradition holds St. Ambrose and St. Augustine sang it together at Augustine's baptism in 387. Say "attributed" and "tradition holds", never "written by" Ambrose. |
| Latin + melody | *Graduale Romanum* (Vatican edition, 1908), p. 115* — **public domain**. Transcription: GregoBase #3561 (`work/sung/C01/tedeum.gabc`). Spelling as printed (*coeli, majestatis*). |
| English | F. X. Lasance, *With God* (New York: Benziger, 1911), "Te Deum Laudamus" — **public domain** (US, pre-1930; Lasance d. 1946). Text via Wikisource. Line by line with the Latin. |
| Length | 29 verses; the guide runs 5:43 at a plain pace. |

## Guide tracks (for Suno's audio upload)

In `work/sung/C01/`, made from the 1908 score: plain organ tone, free rhythm, every note of the chant, pitched for a baritone (do = D).

| File | Covers | Length |
|---|---|---|
| `te-deum-guide.wav` | the whole hymn | 5:43 |
| `te-deum-guide-part1.wav` | *Te Deum laudamus* … *Paraclitum Spiritum* (praise of the Trinity) | 2:26 |
| `te-deum-guide-part2.wav` | *Tu Rex gloriae* … *numerari* (Christ) | 1:33 |
| `te-deum-guide-part3.wav` | *Salvum fac* … *in aeternum* (petitions) | 1:47 |
| `te-deum-guide.mid` | the whole hymn as MIDI, for your DAW | |

**The test:** upload `te-deum-guide-part1.wav` → **Cover**, paste the style and the Part 1 lyrics below. Pass if the vocal follows the guide's notes (recognisably the Te Deum) and sings the Latin clearly. If it does, do parts 2 and 3 the same way (or the whole file, if Suno takes 5:43), then join them in your session.

## Suno

**Style:**
```
gregorian jazz, traditional gregorian chant melody sung faithfully, solo male chant vocal in latin with low male choir answering, free rhythm, phrygian mode, low organ drone, upright bass, soft rhodes, brushed cymbal swells, flugelhorn answering between verses, vast cathedral reverb, solemn joy, thanksgiving, unhurried, no drum groove, no pop chorus
```

**Lyrics, Part 1:**
```
[Intro: low drone]

[Verse: solo voice]
Te Deum laudamus: te Dominum confitemur.
Te aeternum Patrem omnis terra veneratur.

[Verse: choir answers]
Tibi omnes Angeli, tibi coeli et universae potestates:
Tibi Cherubim et Seraphim incessabili voce proclamant:

[Verse: slower, fuller]
Sanctus, Sanctus, Sanctus Dominus Deus Sabaoth.
Pleni sunt coeli et terra majestatis gloriae tuae.

[Verse]
Te gloriosus Apostolorum chorus:
Te Prophetarum laudabilis numerus:
Te Martyrum candidatus laudat exercitus.
Te per orbem terrarum sancta confitetur Ecclesia:

[Verse: choir]
Patrem immensae majestatis:
Venerandum tuum verum, et unicum Filium:
Sanctum quoque Paraclitum Spiritum.
```

**Lyrics, Part 2:**
```
[Verse: solo voice]
Tu Rex gloriae, Christe.
Tu Patris sempiternus es Filius.
Tu ad liberandum suscepturus hominem,
non horruisti Virginis uterum.

[Verse: choir answers]
Tu devicto mortis aculeo,
aperuisti credentibus regna coelorum.
Tu ad dexteram Dei sedes, in gloria Patris.
Judex crederis esse venturus.

[Verse: hushed]
Te ergo quaesumus, tuis famulis subveni,
quos pretioso sanguine redemisti.
Aeterna fac cum sanctis tuis in gloria numerari.
```

**Lyrics, Part 3:**
```
[Verse: solo voice]
Salvum fac populum tuum Domine,
et benedic haereditati tuae.
Et rege eos, et extolle illos usque in aeternum.

[Verse: choir answers]
Per singulos dies, benedicimus te.
Et laudamus nomen tuum in saeculum, et in saeculum saeculi.

[Verse]
Dignare Domine die isto sine peccato nos custodire.
Miserere nostri Domine, miserere nostri.
Fiat misericordia tua Domine super nos,
quemadmodum speravimus in te.

[Outro: slow, solo voice]
In te Domine speravi: non confundar in aeternum.

[End: drone fades]
```
No repeats, no added words: the hymn as sung. (The score prints *horuísti*, a typo in the transcription; the Vatican text is *horruisti*. Check against the page image.)

**Phonetic fallback** (only if Suno anglicises; screen keeps the Latin):
`Deum → DEH-oom · laudamus → lah-oo-DAH-moos · confitemur → kon-fee-TEH-moor · coeli → CHEH-lee · Cherubim → KEH-roo-beem · Seraphim → SEH-rah-feem · incessabili → een-chess-SAH-bee-lee · Sabaoth → SAH-bah-ot · majestatis → mah-yes-TAH-tees · Ecclesia → ek-KLEH-zee-ah · Paraclitum → pah-RAH-klee-toom · suscepturus → soo-shep-TOO-roos · aculeo → ah-KOO-leh-oh · quaesumus → KWEH-zoo-moos · haereditati → eh-reh-dee-TAH-tee · saeculum → SEH-koo-loom · custodire → koo-stoh-DEE-reh · confundar → kon-FOON-dar`

## English on screen (Lasance 1911, as printed)

> We praise Thee, O God; we acknowledge Thee to be our Lord. All the earth worships Thee, the Father everlasting. To Thee all the angels cry aloud; the heavens, and all the heavenly powers. To Thee the cherubim and seraphim continually do cry: Holy, holy, holy, Lord God of Sabaoth. Heaven and earth are full of the majesty of Thy glory. The glorious choir of the apostles praises Thee. The admirable company of the prophets praises Thee. The noble army of the martyrs praises Thee. The holy Church throughout the world acknowledges Thee. The Father of infinite majesty; Thy adorable, true, and only Son; Also, the Holy Ghost, the Comforter.
>
> Thou, O Christ, art the King of glory. Thou art the everlasting Son of the Father. When Thou didst take upon Thee to deliver man. Thou didst not disdain the Virgin's womb. Having overcome the sting of death, Thou didst open the kingdom of heaven to all believers. Thou sittest at the right hand of God, in the glory of the Father. We believe that Thou shalt come to be our Judge. We therefore pray Thee to help Thy servants, whom Thou hast redeemed with Thy precious blood. Make them to be numbered with Thy saints in glory everlasting.
>
> Save Thy people, O Lord, and bless Thy inheritance. Govern them and raise them up forever. Every day we bless Thee. And we praise Thy name forever; yea, forever and ever. Vouchsafe, O Lord, this day, to keep us from sin. Have mercy on us, O Lord, have mercy on us. Let Thy mercy, O Lord, be upon us, as we have hoped in Thee. In Thee, O Lord, I have hoped; let me never be confounded.

## Credit (if it goes ahead)

> **Te Deum — the Church's hymn of thanksgiving**
> Words: traditional, attributed to St. Nicetas of Remesiana (c. 400). Melody: the solemn tone, *Graduale Romanum* (1908).
> English: F. X. Lasance, *With God* (1911).
> Traditional Gregorian chant, arranged and produced by Luis E. Bonilla for All Saints, made with AI tools (Suno).

Screen credits: Words · Traditional (attr. St. Nicetas, c. 400) / English · F. X. Lasance (1911) / Chant · *Graduale Romanum* (1908) / Arrangement · Luis E. Bonilla.

## Video art (Nano Banana, only if the test passes)

Portrait **3:4**, save as `work/sung/C01/art.png`.

```
Christ Pantocrator enthroned in glory, surrounded by choirs of saints and angels singing: on his right the apostles, on his left prophets and martyrs in white robes holding palms, cherubim and seraphim with red and blue wings around the throne. A traditional Byzantine icon: egg tempera on a wooden panel, burnished gold-leaf background, flat stylized figures with bold dark outlines, elongated proportions, inverse perspective, solemn non-naturalistic faces with large calm eyes, deep reds, ultramarine and ochre, subtle craquelure and aged patina. Christ upright and central, large, in the upper two thirds. Reverent and devotional. Vertical composition. The painting fills the entire image edge to edge: no panel edge, no border, no frame. No text, no letters, no inscriptions.
```
