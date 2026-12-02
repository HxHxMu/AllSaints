"""YouTube channel Home tab shelves (channelSections). `python pipeline.py yt-home` lists them; `yt-home apply` rebuilds the layout."""
import datetime as dt
from common import log, http as session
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
