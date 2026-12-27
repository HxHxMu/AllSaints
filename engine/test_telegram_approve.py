"""Offline tests for the Approve button: only the latest review card of an episode in review, never the backup voice.
Telegram and state are stubbed; nothing touches the network or state/."""
import json, tempfile, unittest
from pathlib import Path
from unittest import mock

import telegram


def tap(msg_id, ep_id="2026-12-27"):
    return {"update_id": 5, "callback_query": {"id": "c", "data": f"approve:{ep_id}", "_answered": True,
                                               "message": {"message_id": msg_id, "chat": {"id": 1}}}}


class Approve(unittest.TestCase):
    def run_tap(self, ep, msg_id):
        saved, sent = [], []
        with mock.patch.object(telegram, "_fetch_updates", return_value=[tap(msg_id)]), \
             mock.patch.object(telegram, "load_json", return_value={"offset": 0, "pending": None}), \
             mock.patch.object(telegram, "save_json"), \
             mock.patch.object(telegram, "load_config", return_value={"telegram_chat_id": 1}), \
             mock.patch.object(telegram, "load_episode", return_value=ep), \
             mock.patch.object(telegram, "save_episode", side_effect=lambda e: saved.append(dict(e))), \
             mock.patch.object(telegram, "send", side_effect=lambda t, **k: sent.append(t)), \
             mock.patch.object(telegram, "api", side_effect=lambda m, **k: self.calls.append((m, k)) or {}), \
             mock.patch.object(telegram, "CONFIRM", self.confirm):
            telegram.process_updates()
        return saved, sent

    def setUp(self):
        self.calls = []
        self.confirm = Path(tempfile.mkdtemp()) / "confirm-taps.json"

    def ep(self, **kw):
        return {"id": "2026-12-27", "date": "2026-12-27", "status": "review", "narrator": "gemini:Riko",
                "review_message_id": 42, "saint": {"display_name": "St. Theophanes"}, **kw}

    def test_latest_card_approves(self):
        saved, _ = self.run_tap(self.ep(), 42)
        self.assertEqual(saved[-1]["status"], "approved")
        # the card says "Saving" now and "Approved" only after the commit (confirm_taps)
        self.assertIn("Saving", json.dumps(self.calls[-1], ensure_ascii=False))
        self.assertEqual(json.loads(self.confirm.read_text())[0]["ep"], "2026-12-27")
        with mock.patch.object(telegram, "api", side_effect=lambda m, **k: self.calls.append((m, k)) or {}), \
             mock.patch.object(telegram, "CONFIRM", self.confirm):
            telegram.confirm_taps()
        self.assertIn("Approved", json.dumps(self.calls[-1], ensure_ascii=False))
        self.assertFalse(self.confirm.exists())

    def test_older_card_refused(self):
        saved, sent = self.run_tap(self.ep(), 41)
        self.assertEqual(saved, [])
        self.assertIn("older version", sent[-1])

    def test_mid_redo_refused(self):
        saved, sent = self.run_tap(self.ep(status="redo_requested"), 42)
        self.assertEqual(saved, [])
        self.assertIn("isn't waiting for review", sent[-1])

    def test_backup_voice_refused(self):
        saved, sent = self.run_tap(self.ep(narrator="elevenlabs"), 42)
        self.assertEqual(saved, [])
        self.assertIn("backup voice", sent[-1])


if __name__ == "__main__":
    unittest.main()
