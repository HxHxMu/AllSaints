// POST /api/tap: counts taps on the site's actions (Follow, Share, the candle, Subscribe…) for the dashboard.
// The body is "<action>:<lang>", sent by Base.astro with sendBeacon. Stored as daily totals in KV key "taps"
// ({ "2026-12-21": { "follow:en": 3 } }, the last 120 days). No cookie, IP or page address is kept.
// Two taps in the same instant can count as one (KV has no increment); fine at this traffic.
interface Env { DASH: KVNamespace }

const ACTIONS = new Set([
  "read-home", "watch-home", "play-icon", "watch", "share-top", "share", "share-fb", "card", "follow",
  "follow-instagram", "follow-facebook", "follow-tiktok", "candle", "subscribe",
  "foot-youtube", "foot-instagram", "foot-tiktok", "foot-facebook", "foot-threads", "foot-pinterest",
]);
const HOSTS = /^https?:\/\/(allholysaints\.com|www\.allholysaints\.com|[a-z0-9-]+\.allholysaints\.pages\.dev|localhost(:\d+)?|127\.0\.0\.1(:\d+)?)$/;

export const onRequestPost: PagesFunction<Env> = async ({ request, env }) => {
  const none = new Response(null, { status: 204 });
  if (!env.DASH || !HOSTS.test(request.headers.get("Origin") || "")) return none;
  const body = (await request.text()).slice(0, 40);
  const [action, lang] = body.split(":");
  if (!ACTIONS.has(action) || !["en", "es"].includes(lang)) return none;
  const day = new Date().toLocaleDateString("en-CA", { timeZone: "America/New_York" });
  const all: Record<string, Record<string, number>> = (await env.DASH.get("taps", "json")) || {};
  const key = `${action}:${lang}`;
  all[day] = { ...all[day], [key]: (all[day]?.[key] || 0) + 1 };
  for (const d of Object.keys(all).sort().slice(0, -120)) delete all[d];
  await env.DASH.put("taps", JSON.stringify(all));
  return none;
};
