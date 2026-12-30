"""Integration checks after corpus setup. No network access or cached replays."""

from decimal import Decimal
import json
import subprocess
import sys
import unittest

from scale.corpus import CACHE, OUTPUTS, prepare


@unittest.skipUnless(CACHE.exists(), "run python -m scale.corpus to enable real-data checks")
class ReplayTests(unittest.TestCase):
    def test_pinned_corpus(self):
        corpus = prepare(check=True)
        self.assertEqual((len(corpus.answers), len(corpus.legal)), (2315, 12972))
        self.assertTrue(set(corpus.answers) <= set(corpus.legal))

    def test_separate_processes(self):
        for scenario, final in [("cash", "1000"), ("worked", "1367.04"), ("skip12", "1566")]:
            with self.subTest(scenario=scenario):
                command = [sys.executable, "-m", "scale.replay", "--seed", "42",
                           "--scenario", scenario]
                first = subprocess.check_output(command)
                self.assertEqual(first, subprocess.check_output(command))
                record = json.loads(first)
                self.assertEqual(record["corpus_sha256"],
                                 {k: v["sha256"] for k, v in OUTPUTS.items()})
                self.assertEqual(len(record["visible"][0]["patterns"]), 32)
                self.assertEqual(Decimal(record["ledger_usd"]["final"]), Decimal(final))
