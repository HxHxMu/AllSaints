"""YouTube channel Home tab shelves (channelSections). `python pipeline.py yt-home` lists them; `yt-home apply` rebuilds the layout."""
import datetime as dt
from common import BRAND, log, http as session
from youtube import API, _access_token, _check_channel


def _h(token):
    return {"Authorization": f"Bearer {token}"}


def list_sections(token):
    r = session.get(f"{API}/channelSections", params={"part": "snippet,contentDetails", "mine": "true"}, headers=_h(token), timeout=30)
    if r.status_code != 200:
        raise RuntimeError(f"channelSections.list failed {r.status_code}: {r.text[:300]}")
    return r.json().get("items", [])


def playlists(token):
    out, params = {}, {"part": "snippet", "mine": "true", "maxResults": 50}
    while True:
        d = session.get(f"{API}/playlists", params=params, headers=_h(token), timeout=30).json()
        for it in d.get("items", []):
            out[it["id"]] = it["snippet"]["title"]
        if not d.get("nextPageToken"):
            return out
        params["pageToken"] = d["nextPageToken"]


def show():
    token = _access_token()
    _check_channel(token)
    pls = playlists(token)
    for i, s in enumerate(list_sections(token)):
        sn, cd = s["snippet"], s.get("contentDetails", {})
        ids = cd.get("playlists") or []
        log(f"#{i} {s['id']} type={sn['type']} pos={sn.get('position')} title={sn.get('title')!r} "
            f"playlists={[pls.get(p, p) for p in ids]}")
    log("Playlists:", {v: k for k, v in pls.items()})


def _put(token, method, body, part="snippet,contentDetails"):
    r = session.request(method, f"{API}/channelSections", params={"part": part}, headers=_h(token), json=body, timeout=30)
    if r.status_code != 200:
        raise RuntimeError(f"channelSections.{method} failed {r.status_code}: {r.text[:300]}")
    return r.json()


def apply():
    """Home order: series, popular uploads, this month's saints, regions, music. Re-runnable (also swaps the month shelf)."""
    token = _access_token()
    _check_channel(token)
    pls = {v: k for k, v in playlists(token).items()}
    # the series that leads Home: brand.json youtube.home_series (a series_playlists key); its shelf replaces any earlier series
    yt = BRAND["youtube"]
    series, music = pls[yt["series_playlists"][yt["home_series"]]["title"]], pls["Gregorian Jazz & Sacred Chant"]
    series_ids = {pls[c["title"]] for c in yt["series_playlists"].values() if c["title"] in pls}
    month = pls.get(f"Saints of {dt.date.today().strftime('%B')}")
    secs = list_sections(token)

    def find(pred):
        return next((s for s in secs if pred(s)), None)

    def pl_of(s):
        return (s.get("contentDetails", {}).get("playlists") or [None])[0]
    series_s = find(lambda s: s["snippet"]["type"] == "singleplaylist" and pl_of(s) in series_ids)
    music_s = find(lambda s: s["snippet"]["type"] == "singleplaylist" and pl_of(s) == music)
    region_s = find(lambda s: s["snippet"]["type"] == "multipleplaylists")
    popular_s = find(lambda s: s["snippet"]["type"] == "popularuploads")
    month_names = {f"Saints of {dt.date(2000, m, 1).strftime('%B')}" for m in range(1, 13)}
    month_s = find(lambda s: s["snippet"]["type"] == "singleplaylist" and {v: k for k, v in pls.items()}.get(pl_of(s)) in month_names)
    # the plain Shorts shelf (type undefined, first on the page) duplicates the popular and month shelves
    shorts_s = find(lambda s: s["snippet"]["type"].endswith("undefined") and s["snippet"].get("position") == 0)
    if shorts_s:
        try:
            r = session.delete(f"{API}/channelSections", params={"id": shorts_s["id"]}, headers=_h(token), timeout=30)
            log("Shorts shelf delete:", r.status_code, r.text[:200] if r.status_code >= 300 else "")
        except Exception as e:
            log("Shorts shelf delete failed:", str(e)[:200])

    def sec(kind, pos, ids=None, existing=None, title=None):
        body = {"snippet": {"type": kind, "position": pos}}
        if title:
            body["snippet"]["title"] = title
        if ids:
            body["contentDetails"] = {"playlists": ids}
        if existing:
            body["id"] = existing["id"]
            return _put(token, "PUT", body)
        return _put(token, "POST", body)

    order = [("singlePlaylist", [series], series_s, None),
             ("popularUploads", None, popular_s, None),
             ("singlePlaylist", [month] if month else None, month_s, None),
             ("multiplePlaylists", region_s["contentDetails"]["playlists"] if region_s else None, region_s,
              "Explore Saints by Region"),
             ("singlePlaylist", [music], music_s, None)]
    for pos, (kind, ids, ex, title) in enumerate(order):
        if kind == "singlePlaylist" and not ids:
            log("No playlist for this slot, skipped:", pos)
            continue
        try:
            sec(kind, pos, ids, ex, title)
            log("Shelf set:", pos, kind, ids or "")
        except Exception as e:
            log("Shelf failed:", pos, kind, str(e)[:250])
