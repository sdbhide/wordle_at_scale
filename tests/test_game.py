from dataclasses import replace
from decimal import Decimal
import unittest

from scale.corpus import Corpus
from scale.ledger import Bet, settle
from scale.replay import play, replay, worked_world, worked
from scale.rules import Rules
from scale.world import SPLITS, generate, pools


WORDS = ("apple", "fight", "lemon", "light", "might", "night", "right", "serve", "smile", "table")
FIXTURE = Corpus(WORDS, WORDS)


class WorldTests(unittest.TestCase):
    def test_nested_boards_and_query_keys(self):
        small = generate(FIXTURE, 81)
        big = generate(FIXTURE, 81, 1024)
        self.assertEqual(small.opener, big.opener)
        self.assertEqual(small.boards, big.boards[:32])
        self.assertLess(len({b.answer for b in small.boards}), len(small.boards))
        for b in big.boards:
            self.assertIn(b.payout_pct, (120, 160, 250))
            self.assertEqual(b.decoy is not None, b.kind == "deceptive")
            self.assertNotEqual(b.answer, b.decoy)
        for turn, word in enumerate((small.opener, "lemon", "lemon")):
            row = small.observe(turn, word)
            big.observe(turn, "night")
            self.assertEqual(row.patterns, big.observe(turn, word).patterns[:32])
        self.assertNotEqual(big.observe(1, "lemon").patterns, big.observe(2, "lemon").patterns)
        self.assertEqual(small, generate(FIXTURE, 81))

    def test_splits(self):
        seen = set()
        reserved, _ = pools(FIXTURE, "heldout")
        self.assertTrue(reserved)
        self.assertTrue(set(reserved) <= set(FIXTURE.legal))
        for split in SPLITS:
            answers, openers = pools(FIXTURE, split)
            self.assertFalse(seen.intersection(openers))
            seen.update(openers)
            if split != "heldout":
                self.assertFalse(set(answers).intersection(reserved))
            game = generate(FIXTURE, 42, split=split)
            self.assertIn(game.opener, openers)
            self.assertTrue(all(b.answer in answers for b in game.boards))

    def test_pass_and_limits(self):
        world = generate(FIXTURE, 15)

        def policy(history):
            self.assertEqual(set(vars(history[-1])),
                             {"query", "patterns", "payouts_pct", "equity_cents"})
            return "night" if len(history) <= 5 else ()

        result = play(world, FIXTURE, policy)
        self.assertEqual(result["ledger_usd"]["final"], 950)
        self.assertEqual(replay(FIXTURE)["ledger_usd"]["final"], 1000)
        for invalid in (lambda _: "xxxxx", lambda _: "light"):
            with self.assertRaises(ValueError):
                play(world, FIXTURE, invalid)
        with self.assertRaises(ValueError):
            generate(FIXTURE, 15, 31)


class SettlementTests(unittest.TestCase):
    def setUp(self):
        self.world = worked_world(generate(FIXTURE, 42))

    def test_worked_game(self):
        result = replay(FIXTURE, scenario="worked")
        rows = [tuple(row["patterns"][i - 1] for i in (3, 12, 27)) for row in result["visible"]]
        self.assertEqual(rows, [("02222", "02222", "20000"), ("00001", "00000", "22222"),
                                ("22222", "22222", "10000")])
        ledger = result["ledger_usd"]
        self.assertFalse(ledger["wagers"][1]["win"])
        self.assertEqual(ledger["borrowed"], 196)
        self.assertEqual(ledger["interest"], Decimal("1.96"))
        self.assertEqual(ledger["fees"], 3)
        self.assertEqual(ledger["final"], Decimal("1367.04"))
        self.assertEqual(replay(FIXTURE, scenario="skip12")["ledger_usd"]["final"], 1566)
        old = Rules(transaction_fee_cents=0, max_bets=4)
        for mode, value in [("worked", "1370.04"), ("skip12", "1568")]:
            self.assertEqual(replay(FIXTURE, scenario=mode, rules=old)["ledger_usd"]["final"],
                             Decimal(value))

    def test_hidden_answer_changes_only_settlement(self):
        boards = list(self.world.boards)
        boards[11] = replace(boards[11], answer="right")
        other = replace(self.world, boards=tuple(boards))
        a, b = (play(w, FIXTURE, worked) for w in (self.world, other))
        self.assertEqual(a["visible"], b["visible"])
        self.assertEqual(a["actions"], b["actions"])
        self.assertNotEqual(settle(self.world, 2, (Bet(12, "fight", 5),), WORDS),
                            settle(other, 2, (Bet(12, "fight", 5),), WORDS))

    def test_prd_ledger_and_insolvency(self):
        for answer, amount in [("night", "740.84"), ("fight", "-199.96")]:
            bets = (Bet(3, answer, 60), Bet(27, "night", 60))
            ledger = settle(self.world, 2, bets, WORDS)
            self.assertEqual(ledger["final"], Decimal(amount))
            self.assertEqual(ledger["insolvent"], amount.startswith("-"))

    def test_boundaries(self):
        for cap, limit, expected in [(0, 150, 0), (32, 100, 20), (32, 150, 30)]:
            self.assertEqual(Rules(max_bets=cap, exposure_pct=limit).max_count(32), expected)
        for n in (5, 12):
            settle(self.world, 0, tuple(Bet(i+1, "night", 5) for i in range(n)), WORDS)
        invalid = [(Bet(3, "night", pct),) for pct in (0, -5, 6, 65, 5.0)]
        invalid.extend([(Bet(0, "night", 5),), (Bet(33, "night", 5),),
                        (Bet(3, "xxxxx", 5),), (Bet(3, "night", 5),) * 2,
                        tuple(Bet(i+1, "night", 5) for i in range(13)),
                        tuple(Bet(i+1, "night", 55) for i in range(3))])
        for bets in invalid:
            with self.assertRaises(ValueError):
                settle(self.world, 0, bets, WORDS)
