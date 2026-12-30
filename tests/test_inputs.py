from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from scale import corpus
from scale.feedback import feedback


class FeedbackTests(unittest.TestCase):
    def test_fixed_patterns(self):
        for guess, target, expected in [
            ("NIGHT", "NIGHT", "22222"),
            ("LEMON", "FIGHT", "00000"),
            ("LEMON", "NIGHT", "00001"),
            ("ALLEY", "APPLE", "21010"),
            ("EERIE", "SERVE", "02202"),
        ]:
            with self.subTest(guess=guess, target=target):
                self.assertEqual(feedback(guess, target), expected)
        self.assertEqual(int(feedback("night", "NIGHT"), 3), 242)

    def test_both_boundaries(self):
        for bad in (None, 42, b"night", "four", "longer", "naïve", "word!", "night\n"):
            for pair in ((bad, "night"), ("night", bad)):
                with self.assertRaises(ValueError):
                    feedback(*pair)


def spec(data, count):
    return dict(count=count, sha256=sha256(data).hexdigest())


class CorpusTests(unittest.TestCase):
    def setUp(self):
        self.raw = {corpus.ANSWERS: b"night\nfight", corpus.EXTRA: b"lemon\n"}
        self.pins = {name: spec(data, len(data.splitlines())) for name, data in self.raw.items()}

    def test_sorted_union_and_encoding(self):
        words = corpus.build(self.raw, self.pins)
        self.assertEqual(words.normalized(), {
            "answers.txt": b"fight\nnight\n", "legal.txt": b"fight\nlemon\nnight\n"
        })

    def test_invalid_inputs_even_with_matching_digest(self):
        for data, count in [(b"abCde", 1), (b"abcd", 1), (b"abcdef", 1),
                            (b"abcd1", 1), ("naïve".encode(), 1), (b"night\nnight", 2),
                            (b"night\n\n", 2), (b"night", 2)]:
            with self.assertRaises(ValueError):
                corpus.validate("fixture", data, spec(data, count))
        self.raw[corpus.EXTRA] = b"fight"
        self.pins[corpus.EXTRA] = spec(b"fight", 1)
        with self.assertRaisesRegex(ValueError, "overlap"):
            corpus.build(self.raw, self.pins)

    @patch("scale.corpus.urlopen", side_effect=AssertionError("unexpected network"))
    def test_local_and_cache_fail_closed(self, _):
        with TemporaryDirectory() as tmp:
            directory = Path(tmp)
            path = directory / corpus.ANSWERS
            with self.assertRaises(FileNotFoundError):
                corpus.prepare(directory, check=True)
            with self.assertRaises(FileNotFoundError):
                corpus.prepare(directory, local=directory)
            for name, data in self.raw.items():
                (directory / name).write_bytes(data)
            path.write_bytes(b"light\nfight")
            with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
                corpus.build({name: (directory / name).read_bytes() for name in self.raw},
                             self.pins)
            with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
                corpus.prepare(directory, local=directory)
            self.assertFalse((directory / "legal.txt").exists())
