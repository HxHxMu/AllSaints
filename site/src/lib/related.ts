// Ways to read on from one saint to the next: related saints (end of each saint page), the A–Z of first
// names (/saints-by-name/) and seven saints to start with (/start/). All worked out from the episodes at build.
import { saintsIn, type Lang, type Saint, type Text } from "./episodes";
import { topicSlug } from "./topics";

type S = Saint & Text;

// "c. 1150 – 1197" → 12; "fl. 7th century" → 7; "traditionally fifth century" → 5; none → null
const WORDS: Record<string, number> = { first: 1, second: 2, third: 3, fourth: 4, fifth: 5, sixth: 6, seventh: 7, eighth: 8, ninth: 9, tenth: 10 };
export function century(dates: string): number | null {
  const ord = dates.match(/(\d{1,2})(?:st|nd|rd|th)\s+century/i) || dates.match(/\b(first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth)\s+century/i);
  if (ord) return Number(ord[1]) || WORDS[ord[1].toLowerCase()];
  const years = [...dates.matchAll(/\b(\d{2,4})\b/g)].map((m) => Number(m[1]));
  if (!years.length) return null;
  return Math.floor((years.at(-1)! - 1) / 100) + 1; // the century they died in
}

const keys = (list: string[]) => new Set(list.map(topicSlug).filter(Boolean));

// Up to three saints who share a patronage or a place, then the same region and century, then the same region.
// Each comes with the reason, so the reader knows why it is there.
export function related(s: S, lang: Lang, n = 3): { saint: S; why: string }[] {
  const pat = keys(s.patronages), pla = keys(s.places), c = century(s.dates);
  const W = lang === "es"
    ? { patron: (p: string) => `También patrono de ${p.toLowerCase()}`, place: (p: string) => `También de ${p}`, century: (n: number) => `También del siglo ${roman(n)}`, region: "De la misma tierra" }
    : { patron: (p: string) => `Also patron of ${p.toLowerCase()}`, place: (p: string) => `Also of ${p}`, century: (n: number) => `Also of the ${ordinal(n)} century`, region: "From the same part of the world" };
  return saintsIn(lang)
    .filter((o) => o.id !== s.id)
    .map((o) => {
      const p = o.patronages.find((x) => pat.has(topicSlug(x)));
      const l = o.places.find((x) => pla.has(topicSlug(x)));
      const sameC = c !== null && century(o.dates) === c;
      const sameR = !!s.continent && o.continent === s.continent;
      const score = (p ? 4 : 0) + (l ? 4 : 0) + (sameC ? 2 : 0) + (sameR ? 1 : 0);
      const why = p ? W.patron(p) : l ? W.place(l) : sameC ? W.century(c!) : sameR ? W.region : "";
      return { saint: o, why, score };
    })
    .filter((r) => r.score > 0)
    // ties: the nearest feast day first, so the block changes from saint to saint
    .sort((a, b) => b.score - a.score || dayGap(a.saint.date, s.date) - dayGap(b.saint.date, s.date))
    .slice(0, n)
    .map(({ saint, why }) => ({ saint, why }));
}
const dayGap = (a: string, b: string) => Math.abs(Date.parse(a) - Date.parse(b));
const ordinal = (n: number) => `${n}${n % 100 >= 11 && n % 100 <= 13 ? "th" : ["th", "st", "nd", "rd"][n % 10] || "th"}`;
const roman = (n: number) => [[10, "X"], [9, "IX"], [5, "V"], [4, "IV"], [1, "I"]].reduce((r, [v, x]) => { while (n >= (v as number)) { r += x; n -= v as number; } return r; }, "" as string);

// First names: "Saint Laurence O'Toole" → Laurence; "Saints Vitalis and Agricola" → Vitalis, Agricola;
// "San Vital y San Agrícola" → Vital, Agrícola. A saint with two names is listed under each.
const PREFIX = /^(Saints?|Sts?\.|San|Santo|Santa|Santos|Santas)\s+/i;
export function firstNames(name: string): string[] {
  return name.replace(PREFIX, "").split(/\s+(?:and|y|e)\s+/).map((part) => part.replace(PREFIX, "").split(/\s+/)[0]).filter(Boolean);
}
export const nameSlug = (n: string) => topicSlug(n);

export type NameGroup = { name: string; slug: string; saints: S[] };
export function byName(lang: Lang): { letter: string; names: NameGroup[] }[] {
  const map = new Map<string, NameGroup>();
  for (const s of saintsIn(lang)) for (const n of firstNames(s.name)) {
    const slug = nameSlug(n);
    const g = map.get(slug) || { name: n, slug, saints: [] };
    if (!g.saints.includes(s)) g.saints.push(s);
    map.set(slug, g);
  }
  const groups = [...map.values()].sort((a, b) => a.name.localeCompare(b.name, lang));
  const letters = new Map<string, NameGroup[]>();
  for (const g of groups) {
    const L = g.name.normalize("NFD")[0].toUpperCase();
    letters.set(L, [...(letters.get(L) || []), g]);
  }
  return [...letters].map(([letter, names]) => ({ letter, names }));
}

// Seven saints to begin with: spread across centuries and parts of the world, women and men, martyrs and not,
// each with a video. Picked greedily for variety; the first pick is the oldest story. Stable from build to build
// unless a pin below changes it (STARTERS: English slugs, in order, to choose them by hand).
const STARTERS: string[] = [];
export function starters(lang: Lang, n = 7): S[] {
  const list = saintsIn(lang).filter((s) => s.youtubeId && s.story.length >= 4);
  const en = saintsIn("en");
  const pinned = STARTERS.map((slug) => list.find((s) => en.find((e) => e.id === s.id)?.slug === slug)).filter((s): s is S => !!s);
  if (pinned.length >= n) return pinned.slice(0, n);
  const picked: S[] = [...pinned];
  const pool = list.filter((s) => !picked.includes(s));
  const female = (s: S) => /^Santas?\b/.test(s.es?.name || s.name); // the Spanish title says it
  while (picked.length < n && pool.length) {
    let best = 0, bestScore = -Infinity;
    pool.forEach((s, i) => {
      const c = century(s.dates) ?? 0;
      let score = 0;
      for (const p of picked) {
        if (p.continent === s.continent) score -= 3;
        const pc = century(p.dates) ?? 0;
        score -= Math.max(0, 4 - Math.abs(pc - c)); // closer centuries cost more
        if (p.martyr === s.martyr) score -= 1;
        if (female(p) === female(s)) score -= 1;
      }
      score += Math.min(s.story.length, 8) * 0.1; // fuller stories break ties
      if (!picked.length) score = -c; // start with the oldest
      if (score > bestScore) { bestScore = score; best = i; }
    });
    picked.push(pool.splice(best, 1)[0]);
  }
  // read in history's order: the Church's story from the first centuries to the last
  return picked.sort((a, b) => (century(a.dates) ?? 0) - (century(b.dates) ?? 0));
}
