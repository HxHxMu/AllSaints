from pathlib import Path
import unittest

import tts


def heard(text):
    return [(w, 0, 0) for w in text.split()]


class SpokenOk(unittest.TestCase):
    line = "In legend, a monk on trial tears his tunic, revealing the judge's daughter.".split()

    def test_exact_line(self):
        self.assertTrue(tts._spoken_ok(self.line, heard("in legend a monk on trial tears his tunic revealing the judge's daughter")))

    def test_instruction_read_aloud(self):
        self.assertFalse(tts._spoken_ok(self.line, heard("Say calmly and reverently in legend a monk on trial tears his tunic revealing the judge's daughter")))

    def test_notes_read_aloud(self):
        self.assertFalse(tts._spoken_ok(self.line, heard("the master storyteller a warm deep " * 20)))

    def test_nothing_heard(self):
        self.assertFalse(tts._spoken_ok(self.line, []))


if __name__ == "__main__":
    unittest.main()


class SpelledNumbers(unittest.TestCase):
    def test_year_heard_as_digits(self):
        line = "Theophanes lived to see iconoclasm defeated in eight forty-two.".split()
        heard = [(w,) for w in "Theophanes lived to see iconoclasm defeated in 842.".split()]
        self.assertTrue(tts._spoken_ok(line, heard))

    def test_other_word_still_rejected(self):
        line = "He died in eight forty-two.".split()
        heard = [(w,) for w in "He died in the end.".split()]
        self.assertFalse(tts._spoken_ok(line, heard))



class DailyQuota(unittest.TestCase):
    class R:
        def __init__(self, code, text):
            self.status_code, self.text = code, text

    def test_per_day_is_daily(self):
        self.assertTrue(tts._daily_quota(self.R(429, '{"quotaId": "GenerateRequestsPerDayPerProjectPerModel"}')))

    def test_per_minute_is_not(self):
        self.assertFalse(tts._daily_quota(self.R(429, '{"quotaId": "GenerateRequestsPerMinutePerProjectPerModel"}')))

    def test_no_fallback_on_daily_quota(self):
        from unittest import mock
        script = {"beats": [{"text": "Amen.", "role": "close"}]}
        with mock.patch.dict(tts.BRAND["voice"], {"provider": "gemini"}), \
             mock.patch.object(tts, "_gemini_beat", side_effect=tts.QuotaExhausted("x")), \
             mock.patch.object(tts, "_elevenlabs_beat") as eleven:
            with self.assertRaises(tts.QuotaExhausted):
                tts.synthesize(script, Path("/nonexistent"))
            eleven.assert_not_called()
