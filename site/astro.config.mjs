import { defineConfig } from "astro/config";
import sitemap from "@astrojs/sitemap";
import { readdirSync, readFileSync } from "node:fs";

// The patron/place index pages are noindex while empty (TopicIndex.astro), so leave them out of the sitemap too.
const visible = new Set(process.env.SITE_ALL === "1" ? ["published", "approved", "review", "publishing"] : ["published"]);
const dir = new URL("../state/episodes/", import.meta.url);
const eps = readdirSync(dir).filter((f) => f.endsWith(".json") && !f.startsWith("."))
  .map((f) => JSON.parse(readFileSync(new URL(f, dir), "utf8"))).filter((e) => e.script && visible.has(e.status));
const has = (pick) => eps.some((e) => pick(e)?.length);
const empty = [
  ...(has((e) => e.script.patronages) ? [] : ["/patrons/"]), ...(has((e) => e.es?.patronages) ? [] : ["/es/patronos/"]),
  ...(has((e) => e.script.places) ? [] : ["/places/"]), ...(has((e) => e.es?.places) ? [] : ["/es/lugares/"]),
];
// Patron/place pages with a single saint are thin (~65 words): noindex (TopicView.astro) and out of the sitemap until a second saint joins.
const slugify = (s) => s.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
const thin = new Set();
for (const [base, pick] of [["/patrons/", (e) => e.script.patronages], ["/es/patronos/", (e) => e.es?.patronages],
  ["/places/", (e) => e.script.places], ["/es/lugares/", (e) => e.es?.places]]) {
  const n = new Map();
  for (const e of eps) for (const s of new Set((pick(e) || []).map(slugify).filter(Boolean))) n.set(s, (n.get(s) || 0) + 1);
  for (const [s, c] of n) if (c < 2) thin.add(`${base}${s}/`);
}

export default defineConfig({
  site: "https://allholysaints.com",
  trailingSlash: "always",
  integrations: [sitemap({
    filter: (page) => !/\/(check-email|subscribed|dash|today|hoy|card|tarjeta)\/$/.test(page) && !empty.some((p) => new URL(page).pathname === p) && !thin.has(new URL(page).pathname),
  })],
  build: { inlineStylesheets: "always" },
  vite: { server: { fs: { allow: [".."] } } },
});
