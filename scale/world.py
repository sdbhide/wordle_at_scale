"""Hidden world generation and the visible observation boundary."""

from dataclasses import dataclass
import json
from random import Random

from .corpus import Corpus
from .feedback import feedback
from .rules import Rules

GENERATOR = "Python random.Random MT19937, JSON string seed v2, streams-v1"
SPLITS = ("train", "validation", "test", "heldout")


def stream(*parts):
    return Random(json.dumps(parts, separators=(",", ":")))


def pools(corpus, split):
    """Partition identities before any world draws. Keep the legal dictionary intact."""
    if split == "demo":
        return corpus.answers, corpus.legal
    if split not in SPLITS:
        raise ValueError("unknown split")
    openers = list(corpus.legal)
    stream("opener-partition-v1").shuffle(openers)
    answers = list(corpus.answers)
    stream("answer-partition-v1").shuffle(answers)
    if len(answers) < 4:
        raise ValueError("split fixtures need at least four answers for distinct decoys")
    reserved = max(2, len(answers) // 10)
    population = answers[:reserved] if split == "heldout" else answers[reserved:]
    return tuple(population), tuple(openers[SPLITS.index(split)::len(SPLITS)])


@dataclass(frozen=True)
class Board:
    answer: str
    kind: str
    payout_pct: int
    decoy: str | None = None


@dataclass(frozen=True)
class Observation:
    query: str
    patterns: tuple[str, ...]
    payouts_pct: tuple[int, ...]
    equity_cents: int


@dataclass(frozen=True)
class World:
    seed: int
    split: str
    opener: str
    boards: tuple[Board, ...]
    rules: Rules

    def pattern(self, number, turn, query):
        board = self.boards[number - 1]
        key = (self.split, self.seed, number, turn, query)
        use_decoy = board.decoy and stream(*key, "lie").randrange(100) < self.rules.decoy_pct
        tiles = feedback(query, board.decoy if use_decoy else board.answer)
        rate = self.rules.high_noise_pct if board.kind == "noisy" else self.rules.noise_pct
        rng = stream(*key, "tiles")
        return "".join(
            str((int(tile) + rng.choice((1, 2))) % 3) if rng.randrange(100) < rate else tile
            for tile in tiles
        )

    def observe(self, turn, query):
        if not 0 <= turn <= self.rules.max_probes:
            raise ValueError("probe limit exceeded")
        return Observation(
            query,
            tuple(self.pattern(i, turn, query) for i in range(1, len(self.boards) + 1)),
            tuple(board.payout_pct for board in self.boards),
            self.rules.starting_cents - turn * self.rules.probe_cents,
        )


def generate(corpus: Corpus, seed: int, count=32, split="demo", rules=Rules()):
    if count < 32:
        raise ValueError("a game needs at least 32 boards")
    answers, openers = pools(corpus, split)
    opener = stream(split, seed, "opener").choice(openers)
    boards = []
    for number in range(1, count + 1):
        key = (split, seed, number)
        index = stream(*key, "truth").randrange(len(answers))
        payout = stream(*key, "payout").choice(rules.payouts_pct)
        roll = stream(*key, "type").randrange(100)
        decoy = None
        if roll < rules.reliable_pct:
            kind = "reliable"
        elif roll < rules.reliable_pct + rules.noisy_pct:
            kind = "noisy"
        else:
            kind = "deceptive"
            other = stream(*key, "decoy").randrange(len(answers) - 1)
            decoy = answers[other + (other >= index)]
        boards.append(Board(answers[index], kind, payout, decoy))
    return World(seed, split, opener, tuple(boards), rules)
