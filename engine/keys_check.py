"""Weekly check that every paid or quota-limited service still answers with the GitHub keys (run after the Monday token
refresh, or `pipeline.py keys-check`). 2026-12-27: GitHub's ElevenLabs key was dead and the Gemini project was out of
daily quota, and nothing said so until episodes failed. Telegram hears only about problems; the log lists everything.
Costs: one 1-token Haiku call, one one-word Gemini speech request (of 100 a day); the rest are free reads."""
from common import BRAND, HAIKU_FALLBACK, env, http, load_config, log

ANTHROPIC_MODEL = HAIKU_FALLBACK[0]


def _anthropic():
    r = http.post("https://api.anthropic.com/v1/messages", timeout=60,
                  headers={"x-api-key": env("ANTHROPIC_API_KEY", required=True), "anthropic-version": "2023-06-01"},
                  json={"model": ANTHROPIC_MODEL, "max_tokens": 1, "messages": [{"role": "user", "content": "Amen"}]})
    if r.ok:
        return None
    msg = (r.json().get("error") or {}).get("message", r.text[:200]) if r.headers.get("content-type", "").startswith("application/json") else r.text[:200]
    return f"Anthropic {r.status_code}: {msg}"


def _gemini():
    import tts
    g = BRAND["voice"]["gemini"]
    body = {"contents": [{"parts": [{"text": "Amen."}]}],
            "generationConfig": {"responseModalities": ["AUDIO"],
                                 "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": g["voice"]}}}}}
    r = http.post(tts.GEMINI_API.format(model=g["model"]), json=body, timeout=60,
                  headers={"x-goog-api-key": env("GEMINI_API_KEY", required=True)})
    if r.ok:
        return None
    if tts._daily_quota(r):
        return "Gemini voice: today's quota (100 requests) is already used up"
    return f"Gemini voice {r.status_code}: {r.text[:200]}"


def _elevenlabs():
    key = env("ELEVENLABS_API_KEY")
    if not key:
        return None  # the backup voice is optional
    r = http.get("https://api.elevenlabs.io/v1/user/subscription", headers={"xi-api-key": key}, timeout=30)
    if r.status_code == 401:
        if "missing_permissions" in r.text:  # a speech-only key can't read the account: valid, just not checkable
            return None
        status = ((r.json().get("detail") or {}).get("status") if r.text.startswith("{") else None) or "refused"
        return f"ElevenLabs (backup voice): key {status.replace('_', ' ')} (401) – replace it or remove it"
    if r.ok:
        s = r.json()
        left = s.get("character_limit", 0) - s.get("character_count", 0)
        if left < 2000:  # about two episodes
            return f"ElevenLabs (backup voice): {left} characters left this month"
    return None


def _youtube():
    import youtube
    got = youtube.me()
    want = (load_config().get("youtube_channel") or "").lower().lstrip("@")
    if not isinstance(got, dict) or (got.get("handle") or "").lower().lstrip("@") != want:
        return f"YouTube token is for {got}, not @{want}"
    return None


def _telegram():
    r = http.get(f"https://api.telegram.org/bot{env('TELEGRAM_BOT_TOKEN', required=True)}/getMe", timeout=30)
    return None if r.ok else f"Telegram bot token refused ({r.status_code})"


CHECKS = {"Anthropic": _anthropic, "Gemini voice": _gemini, "ElevenLabs": _elevenlabs, "YouTube": _youtube, "Telegram": _telegram}


def main(notify=True):
    problems = []
    for name, fn in CHECKS.items():
        try:
            p = fn()
        except Exception as e:
            p = f"{name}: check failed – {type(e).__name__}: {str(e)[:200]}"
        log(f"keys-check {name}: {p or 'ok'}")
        if p:
            problems.append(p)
    if problems and notify:
        import telegram
        telegram.send("🔑 Weekly key check found problems:\n• " + "\n• ".join(problems))
    return problems
