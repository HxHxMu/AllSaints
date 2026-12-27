"""Offline: a voice-only redo reuses the script and the release's art, and never calls research or Claude."""
import sys, types, unittest
from pathlib import Path
from unittest import mock

import generate


class VoiceOnly(unittest.TestCase):
    def test_reuses_script_and_art(self):
        storage = types.ModuleType("storage")
        storage.download = lambda url, dest: dest
        ep = {"id": "2026-12-29", "date": "2026-12-29", "status": "redo_requested", "caption": "c",
              "redo": {"new_saint": False, "note": None, "voice_only": True},
              "script": {"saint": {"name": "Saint T"}, "beats": []}, "saint_pick": {"qid": "Q1"},
              "assets": {"art-beat0.png": "u0", "art-cover.png": "u1"},
              "art_map": {"0": {"image": "art-beat0.png", "w": 1, "h": 1}, "cover": {"image": "art-cover.png", "w": 1, "h": 1},
                          "close": {"image": "art-beat0.png", "w": 1, "h": 1}}}
        seen = {}
        def narrate(ep_id, final, art_map, work):
            seen["art"] = {k: Path(a["image"]).name for k, a in art_map.items()}
            return {"voiceDuration": 50.0, "narrator": "gemini:Riko"}, {}
        with mock.patch.dict(sys.modules, {"storage": storage, **{m: types.ModuleType(m) for m in ("research", "script", "render", "music")}}), \
             mock.patch.object(generate, "_narrate_and_render", side_effect=narrate), \
             mock.patch.object(generate, "_finish") as finish, \
             mock.patch.object(generate, "build_art") as build_art, \
             mock.patch.object(generate, "save_episode"), \
             mock.patch.object(generate, "load_episode", return_value=ep):
            generate.generate_one(generate.dt.date(2026, 12, 29), upload=True)
        build_art.assert_not_called()
        self.assertEqual(seen["art"], {0: "beat0.png", "cover": "cover.png", "close": "beat0.png"})
        self.assertEqual(ep["narrator"], "gemini:Riko")
        self.assertTrue(finish.call_args.kwargs.get("keep_caption"))


if __name__ == "__main__":
    unittest.main()
