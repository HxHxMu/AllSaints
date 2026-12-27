"""Telegram approval bot (polling, stateless between runs; state lives in state/telegram.json)."""
import json, re, datetime as dt
from common import WORK, env, http, log, load_config, save_config, load_episodes, load_episode, save_episode, load_json, save_json, today

API = "https://api.telegram.org/bot{token}/{method}"


def api(method, files=None, **params):
    url = API.format(token=env("TELEGRAM_BOT_TOKEN", required=True), method=method)
    for k, v in list(params.items()):
        if isinstance(v, (dict, list)):
            params[k] = json.dumps(v)
    r = http.post(url, data=params, files=files, timeout=300)
    js = r.json()
    if not js.get("ok"):
        log("Telegram error", method, js)
    return js.get("result")


def chat_id():
    return load_config().get("telegram_chat_id")


def send(text, **kw):
    cid = chat_id()
    if not cid:
        log("No Telegram chat yet (send /start to the bot)")
        return None
    return api("sendMessage", chat_id=cid, text=text[:4096], disable_web_page_preview=True, **kw)


def buttons(ep_id):
    return {"inline_keyboard": [
        [{"text": "✅ Approve", "callback_data": f"approve:{ep_id}"}, {"text": "🔁 Redo", "callback_data": f"redo:{ep_id}"}],
        [{"text": "✏️ Edit caption", "callback_data": f"caption:{ep_id}"}, {"text": "🔄 New saint", "callback_data": f"newsaint:{ep_id}"}],
    ]}


def send_review(ep):
    """Video review with Approve/Redo/Edit/New-saint buttons, sent as the ~5 MB 720p preview
    (uploading the ~50 MB master timed out from GitHub's runners; Telegram can't fetch GitHub
    release URLs itself). Falls back to a text message with a link and the same buttons."""
    import locations, storage
    from common import WORK
    cid = chat_id()
    if not cid:
        return None
    cfg = load_config()
    fc = ep.get("factcheck") or {}
    head = (f"🕯 {ep['saint']['display_name']} · {ep['saint'].get('feast', '')}\n"
            f"Scheduled: {ep['date']} at {cfg['post_time']} ({cfg['timezone'].split('/')[-1].replace('_', ' ')})\n"
            f"Fact-check: {fc.get('verdict', '?')} · confidence {fc.get('confidence', '?')}%\n"
            f"Note: {fc.get('reviewer_note', '—')}\n"
            f"{locations.review_line(ep)}")
    if ep.get("narrator", "").startswith("elevenlabs"):
        head = ("⚠️ Narrated by the ElevenLabs fallback (Gemini TTS failed). Free-tier audio isn't licensed "
                "for commercial use: tap 🔁 Redo to re-voice it with Gemini.\n\n" + head)
    if ep.get("angle"):
        from common import BRAND
        head = f"🧪 {BRAND.get('angles', {}).get(ep['angle'], {}).get('label', ep['angle'])}\n" + head
    assets = ep.get("assets", {})
    kw = dict(chat_id=cid, caption=head[:1024], supports_streaming="true", width=720, height=1280, reply_markup=buttons(ep["id"]))
    msg = None
    if assets.get("preview.mp4"):
        path = WORK / f"{ep['id']}-preview.mp4"
        storage.download(assets["preview.mp4"], path)
        for attempt in range(3):
            try:
                with open(path, "rb") as f:
                    msg = api("sendVideo", files={"video": f}, **kw)
                if msg:
                    break
            except Exception as e:
                log("Telegram upload failed, retrying:", e)
    if not msg:
        msg = api("sendMessage", chat_id=cid, text=f"{head}\n\n▶️ Watch: {assets.get('video.mp4', '(no video)')}",
                  reply_markup=buttons(ep["id"]))
    send("📝 Caption:\n\n" + ep["caption"] + ("\n\n⚠️ Issues fixed by fact-check:\n- " + "\n- ".join(fc.get("issues", [])) if fc.get("issues") else ""))
    if ep.get("books"):
        send(books_text(ep))
    return msg["message_id"] if msg else None


def books_text(ep):
    """The per-saint books found for the web page. Bookshop can't be checked automatically, so Luis looks."""
    lines = [f"{i}. {b['title']} · {b['author']} ({b.get('year') or '?'})\n   https://bookshop.org/book/{b['isbn']}"
             for i, b in enumerate(ep["books"], 1)]
    return ("📚 Books for the web page (check they're the right saint and in stock):\n" + "\n".join(lines)
            + f"\n\nWrong or unavailable? /nobooks {ep['id']}")


def resend_missing_reviews():
    """Episodes that finished but whose review never reached Telegram (network error) get it now."""
    for ep in load_episodes().values():
        if ep.get("status") == "review" and ep.get("assets") and not ep.get("review_message_id") and ep.get("review_sends", 0) < 3:
            ep["review_sends"] = ep.get("review_sends", 0) + 1
            try:
                ep["review_message_id"] = send_review(ep)
            except Exception as e:
                log("Review re-send failed:", ep["id"], e)
            save_episode(ep)


HELP = """A.S.† Studio commands
/status – upcoming queue
/launch YYYY-MM-DD – set launch date (nothing posts before it)
/time HH:MM – daily post time
/pause · /resume – stop/start publishing
/generate – make missing episodes now
/nobooks YYYY-MM-DD – drop the suggested books from that saint's web page
/loc YYYY-MM-DD <Page ID> – Instagram location for that day's Reel (the Facebook Page ID of the place; remembered
  for later saints of the same place). /loc YYYY-MM-DD <Page ID> <place> names the place; /loc YYYY-MM-DD off = no tag"""


def _set_location(text):
    import locations
    m = re.match(r"/loc\S*\s+(\d{4}-\d{2}-\d{2})\s+(.*)", text.strip(), re.S)
    ep = load_episode(m.group(1)) if m else None
    if not ep:
        return "Usage: /loc 2026-11-12 <Facebook Page ID of the place> [place name]"
    if ep.get("status") in ("publishing", "published"):
        return f"📣 {ep['saint']['display_name']} is already posted; add the location in the Instagram app."
    rest = m.group(2).strip()
    if rest.lower() == "off":
        ep["location"] = {}
        save_episode(ep)
        return f"📍 No location on {ep['saint']['display_name']}'s Reel."
    pid = locations.page_id(rest)
    if not pid:
        return "That doesn't look like a Page ID (digits, e.g. 108143175870935)."
    name = re.sub(r"(https?://\S+|\d{6,20})", "", rest).strip(" ,·-") or (locations.places(ep) or ["?"])[0]
    ep["location"] = {"name": name, "id": pid}
    save_episode(ep)
    locations.remember(name, pid)
    return f"📍 {ep['saint']['display_name']}'s Reel will be tagged at {name} (ID {pid}); saved for later saints of {name}."


def _status_text():
    import locations
    cfg = load_config()
    eps = [e for e in load_episodes().values() if e["date"] >= today().isoformat()]
    eps.sort(key=lambda e: e["date"])
    lines = [f"Launch: {cfg.get('launch_date') or 'not set'} · Post time {cfg['post_time']} · {'⏸ paused' if cfg.get('paused') else '▶️ active'}"]
    icon = {"review": "👀", "approved": "✅", "published": "📣", "generating": "⚙️", "redo_requested": "🔁", "failed": "❌"}
    for e in eps[:14]:
        yt = " · ▶️" if (e.get("youtube") or {}).get("id") else (" · ▶️❌" if (e.get("youtube") or {}).get("error") else "")
        yt += " · 📘" if (e.get("facebook") or {}).get("id") else (" · 📘❌" if (e.get("facebook") or {}).get("error") else "")
        if e["status"] not in ("published", "publishing"):
            yt += " · 📍" if locations.for_episode(e) else " · no 📍"
        lines.append(f"{icon.get(e['status'], '•')} {e['date']} {e.get('saint', {}).get('display_name', '…')} – {e['status']}{yt}")
    return "\n".join(lines)


def _fetch_updates(offset):
    """From the Cloudflare relay (relay/worker.js) when configured: Telegram then pushes updates to it by
    webhook and getUpdates is disabled. The relay drops ids below `offset`, i.e. those already committed."""
    relay = env("TELEGRAM_RELAY_URL")
    if not relay:
        return api("getUpdates", offset=offset, timeout=0, allowed_updates=["message", "callback_query"]) or []
    try:  # a relay outage must not stop publishing; queued updates are picked up next poll
        r = http.get(f"{relay.rstrip('/')}/updates", params={"offset": offset}, timeout=30,
                     headers={"Authorization": f"Bearer {env('TELEGRAM_RELAY_SECRET', '')}"})
        r.raise_for_status()
        return [u for u in r.json() if u["update_id"] >= offset]
    except Exception as e:
        log("Telegram relay unavailable:", e)
        return []


# Buttons that change an episode. Once it is posting or posted they do nothing: Undo then Approve would post the
# Reel again, and Redo / New saint would regenerate a live episode (the old messages keep their buttons).
EP_BUTTONS = ("approve", "unapprove", "redo", "caption", "newsaint")


def _posted(cq, ep):
    text = f"📣 {ep['saint']['display_name']} is already posted, so that button does nothing now."
    _answer(cq, text="Already posted")
    if cq.get("_answered"):  # the relay already showed its own toast ("Approved ✅…"), so say it in the chat
        send(text)
    api("editMessageReplyMarkup", chat_id=cq["message"]["chat"]["id"], message_id=cq["message"]["message_id"],
        reply_markup={"inline_keyboard": [[{"text": f"📣 Posted {ep['date']}", "callback_data": f"noop:{ep['id']}"}]]})


def _answer(cq, **kw):
    if not cq.get("_answered"):  # the relay already answered it the moment it was tapped
        api("answerCallbackQuery", callback_query_id=cq["id"], **kw)


CONFIRM = WORK / "confirm-taps.json"  # this run only (not committed): approvals waiting for the state commit


def _queue_confirm(item):
    items = json.loads(CONFIRM.read_text()) if CONFIRM.exists() else []
    CONFIRM.write_text(json.dumps(items + [item]))


def confirm_taps():
    """After the poll's state commit succeeded: turn each "⏳ Saving" card into "✅ Approved" with Undo."""
    if not CONFIRM.exists():
        return
    for c in json.loads(CONFIRM.read_text()):
        api("editMessageReplyMarkup", chat_id=c["chat_id"], message_id=c["message_id"],
            reply_markup={"inline_keyboard": [[{"text": f"✅ Approved – posts {c['date']}", "callback_data": f"noop:{c['ep']}"}],
                                              [{"text": "↩️ Undo", "callback_data": f"unapprove:{c['ep']}"}]]})
    CONFIRM.unlink()


def process_updates():
    """Handle button presses and messages. Returns list of actions for the pipeline (e.g. 'generate')."""
    st = load_json("telegram.json", {"offset": 0, "pending": None})
    ups = _fetch_updates(st["offset"])
    actions = []
    cfg = load_config()
    for u in ups:
        st["offset"] = u["update_id"] + 1
        if "callback_query" in u:
            cq = dict(u["callback_query"], _answered=u.get("_answered"))
            if cfg.get("telegram_chat_id") and cq["message"]["chat"]["id"] != cfg["telegram_chat_id"]:
                continue
            kind, ep_id = cq["data"].split(":", 1)
            log(f"Telegram button: {kind} {ep_id}")
            if kind == "comppublish":  # the monthly compilation (compilation.py), not an episode
                import compilation
                try:
                    comp = compilation.publish(ep_id)
                    _answer(cq, text="Published 📣")
                    api("editMessageReplyMarkup", chat_id=cq["message"]["chat"]["id"], message_id=cq["message"]["message_id"],
                        reply_markup={"inline_keyboard": [[{"text": "📣 Public on YouTube", "callback_data": f"noop:{ep_id}"}]]})
                    send(f"📣 Saints of {compilation.month_name(ep_id)} is public: {comp['youtube']['url']}")
                except Exception as e:
                    log("Compilation publish failed:", e)
                    _answer(cq, text="Publish failed")
                    send(f"❌ Couldn't publish the compilation: {str(e)[:300]}\nTap Publish again to retry.")
                continue
            ep = load_episode(ep_id)
            if not ep:
                _answer(cq, text="Episode not found")
                continue
            if kind in EP_BUTTONS and ep.get("status") in ("publishing", "published"):
                _posted(cq, ep)
                continue
            if kind == "approve":
                # only the latest review card of an episode in review: on 2026-12-27 an older card's tap posted the
                # backup-voice version while a redo was running
                why = ("it isn't waiting for review right now" if ep.get("status") != "review" else
                       "this card is an older version" if cq["message"]["message_id"] != ep.get("review_message_id") else
                       "it has the backup voice (ElevenLabs free audio isn't licensed for posting); tap 🔁 Redo and send 'voice'"
                       if str(ep.get("narrator", "")).startswith("elevenlabs") else None)
                if why:
                    _answer(cq, text="Not approved")
                    send(f"⚠️ Not approved: {ep['saint']['display_name']} ({ep_id}) – {why}.")
                    continue
                ep["status"] = "approved"
                save_episode(ep)
                _answer(cq, text="Saving…")
                # "✅ Approved" only once the state commit has landed (confirm_taps, the poll's step after Save state);
                # until then the card shows it is saving and has no buttons to tap twice
                chat, mid = cq["message"]["chat"]["id"], cq["message"]["message_id"]
                api("editMessageReplyMarkup", chat_id=chat, message_id=mid,
                    reply_markup={"inline_keyboard": [[{"text": "⏳ Saving the approval…", "callback_data": f"noop:{ep_id}"}]]})
                _queue_confirm({"chat_id": chat, "message_id": mid, "ep": ep_id, "date": ep["date"]})
            elif kind == "unapprove":
                ep["status"] = "review"
                save_episode(ep)
                _answer(cq, text="Back in review")
                api("editMessageReplyMarkup", chat_id=cq["message"]["chat"]["id"], message_id=cq["message"]["message_id"], reply_markup=buttons(ep_id))
            elif kind in ("redo", "caption"):
                st["pending"] = {"kind": kind, "ep": ep_id}
                _answer(cq)
                send("What should change? (e.g. 'stronger hook', 'better art for the second scene', 'slower ending'). Send 'fresh' for a new take, "
                     "or 'voice' to keep the script and art and only record the narration again."
                     if kind == "redo" else "Send the new caption text (I'll keep the sources, credits and hashtags).")
            elif kind == "newsaint":
                ep["status"] = "redo_requested"
                ep["redo"] = {"new_saint": True, "note": None}
                save_episode(ep)
                _answer(cq, text="Picking a different saint…")
                actions.append("generate")
            else:
                _answer(cq)
            continue
        msg = u.get("message") or {}
        text = (msg.get("text") or "").strip()
        cid = msg.get("chat", {}).get("id")
        if not text or not cid:
            continue
        log(f"Telegram message: {text.split()[0] if text.startswith('/') else '(text)'}")
        if text.startswith("/start"):
            if not cfg.get("telegram_chat_id"):
                cfg["telegram_chat_id"] = cid
                save_config(cfg)
                api("sendMessage", chat_id=cid, text="🕯 A.S.† Studio connected. New episodes will arrive here for approval.\n\n" + HELP)
            elif cfg["telegram_chat_id"] == cid:
                api("sendMessage", chat_id=cid, text=HELP)
            continue
        if cid != cfg.get("telegram_chat_id"):
            continue
        if text.startswith("/status"):
            send(_status_text())
        elif text.startswith("/help"):
            send(HELP)
        elif text.startswith("/launch"):
            m = re.search(r"\d{4}-\d{2}-\d{2}", text)
            if m:
                cfg["launch_date"] = m.group(0)
                save_config(cfg)
                send(f"Launch date set: {m.group(0)}. Approved episodes from that day on will publish at {cfg['post_time']}.")
                actions.append("generate")
            else:
                send("Usage: /launch 2026-11-08")
        elif text.startswith("/time"):
            m = re.search(r"(\d{1,2}):(\d{2})", text)
            if m:
                cfg["post_time"] = f"{int(m.group(1)):02d}:{m.group(2)}"
                save_config(cfg)
                send(f"Post time set to {cfg['post_time']}.")
        elif text.startswith("/pause"):
            cfg["paused"] = True
            save_config(cfg)
            send("⏸ Publishing paused.")
        elif text.startswith("/resume"):
            cfg["paused"] = False
            save_config(cfg)
            send("▶️ Publishing resumed.")
        elif text.startswith("/nobooks"):
            m = re.search(r"\d{4}-\d{2}-\d{2}", text)
            ep = load_episode(m.group(0)) if m else None
            if ep:
                ep["books"] = []
                save_episode(ep)
                send(f"📚 Books removed from {ep['saint'].get('display_name', ep['id'])}'s page. The general shelf stays.")
            else:
                send("Usage: /nobooks 2026-11-05")
        elif text.startswith("/loc"):
            send(_set_location(text))
        elif text.startswith("/generate"):
            for e in load_episodes().values():  # failed episodes that gave up get a fresh set of retries
                if e.get("status") == "failed" and e["date"] >= today().isoformat():
                    e["attempts"] = 0
                    save_episode(e)
            actions.append("generate")
            send("⚙️ Generating missing episodes…")
        elif st.get("pending"):
            p = st["pending"]
            ep = load_episode(p["ep"])
            st["pending"] = None
            if not ep:
                continue
            if ep.get("status") in ("publishing", "published"):
                send(f"📣 {ep['saint']['display_name']} is already posted, so nothing was changed.")
                continue
            if p["kind"] == "caption":
                ep["caption_hook_override"] = text
                from captions import build_caption
                ep["caption"] = build_caption(ep)
                save_episode(ep)
                send("✏️ Caption updated:\n\n" + ep["caption"], reply_markup=buttons(ep["id"]))
            else:
                ep["status"] = "redo_requested"
                voice = text.lower().strip(" .!") in ("voice", "voz")  # same script and art, new narration only
                ep["redo"] = {"new_saint": False, "note": None if text.lower() == "fresh" or voice else text,
                              **({"voice_only": True} if voice else {})}
                save_episode(ep)
                send(f"🔁 Redoing {ep['saint']['display_name']}…")
                actions.append("generate")
    save_json("telegram.json", st)
    return actions
