import json, unittest
from pathlib import Path
from captions import build_fb_caption

EP = Path(__file__).resolve().parent.parent / "state" / "episodes"


class FbCaption(unittest.TestCase):
    def test_recent_episodes_fit_facebooks_quality_check(self):
        eps = [json.loads(f.read_text()) for f in sorted(EP.glob("2026-12-*.json")) if not f.name.startswith("._")]
        eps = [e for e in eps if e.get("script")]
        self.assertTrue(eps)
        for e in eps:
            cap = build_fb_caption(e, "https://allholysaints.com/saints/some-very-long-saint-name-of-somewhere/")
            self.assertTrue(10 <= len(cap) <= 400, (e["id"], len(cap)))
            self.assertLess(cap.count("#"), 6)
            self.assertIn("pray for us", cap.lower())
            self.assertIn("AI-generated", cap)


if __name__ == "__main__":
    unittest.main()
