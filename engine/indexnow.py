"""IndexNow: tell Bing (and Yandex, Seznam, Naver; Bing feeds ChatGPT search, Copilot and DuckDuckGo) about
new saint pages the night after they go up, instead of waiting for a crawl. Runs inside the nightly metrics job.
The key is public by design: it must also sit at https://allholysaints.com/<KEY>.txt (site/public/)."""
import datetime as dt
from common import http, load_episodes, log, today
from yt_meta import SITE, MESES, page_url

KEY = "8fe206a7c4524017bd828bffec40c315"
MONTHS = ["january", "february", "march", "april", "may", "june", "july", "august", "september", "october", "november", "december"]


def urls(eps, days=3):
    """Pages that changed in the last few days: each newly published saint (both languages) and its feast-day page."""
    since = today() - dt.timedelta(days=days)
    out = []
    for ep in eps:
        if ep.get("status") != "published" or not ep.get("slug") or dt.date.fromisoformat(ep["date"]) < since:
            continue
        d = dt.date.fromisoformat(ep["date"])
        out += [page_url(ep), f"{SITE}/calendar/{MONTHS[d.month - 1]}-{d.day}/"]
        if (ep.get("es") or {}).get("slug"):
            out += [page_url(ep, "es"), f"{SITE}/es/calendario/{d.day}-de-{MESES[d.month - 1]}/"]
    return (out and [f"{SITE}/", f"{SITE}/es/"]) + out


def ping(eps=None):
    """Submit pages that answer 200 (the site may still be building). Never raises: a missed ping just waits for a crawl."""
    try:
        live = [u for u in urls(eps if eps is not None else list(load_episodes().values())) if http.head(u, timeout=20, allow_redirects=False).status_code == 200]
        if not live:
            return log("IndexNow: nothing new")
        r = http.post("https://api.indexnow.org/indexnow", timeout=30, json={
            "host": SITE.split("//")[1], "key": KEY, "keyLocation": f"{SITE}/{KEY}.txt", "urlList": live})
        log(f"IndexNow: {len(live)} pages -> {r.status_code}")  # 200/202 accepted; 403 = key file not live yet
    except Exception as e:
        log("IndexNow failed:", e)
