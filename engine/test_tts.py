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
