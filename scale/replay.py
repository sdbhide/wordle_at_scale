"""Run a seeded cash policy or the scripted worked example on CPU."""

import argparse
from dataclasses import asdict
from hashlib import sha256
import json
import platform

from .corpus import SOURCES, prepare
from .feedback import feedback
from .ledger import Bet, settle
from .rules import Rules
from .world import Board, GENERATOR, World, generate


class WorkedWorld(World):
    """Only the three illustrated boards have scripted observations."""

    def pattern(self, number, turn, query):
        if number not in (3, 12, 27):
            return super().pattern(number, turn, query)
        board = self.boards[number - 1]
        return feedback(query, board.decoy if number == 12 and turn == 2 else board.answer)


def worked_world(world):
    boards = list(world.boards)
    boards[2] = Board("night", "reliable", 160)
    boards[11] = Board("fight", "deceptive", 250, "night")
    boards[26] = Board("lemon", "reliable", 160)
    return WorkedWorld(world.seed, world.split, "light", tuple(boards), world.rules)


def cash(history):
    return ()


def worked(history, skip=False):
    if len(history) < 3:
        return ("lemon", "night")[len(history) - 1]
    bets = (Bet(3, "night", 50), Bet(12, "night", 20), Bet(27, "lemon", 50))
    return tuple(b for b in bets if not skip or b.board != 12)


def play(world, corpus, policy):
    """Only public observations reach the policy. A tuple ends play, even if empty."""
    history = ()
    query = world.opener
    while True:
        if query not in corpus.legal:
            raise ValueError(f"illegal guess: {query}")
        history += (world.observe(len(history), query),)
        action = policy(history)
        if isinstance(action, tuple):
            break
        query = action
    return {
        "actions": [{"open" if i == 0 else "probe": row.query}
                    for i, row in enumerate(history)] + [{"settle": [asdict(b) for b in action]}],
        "visible": [asdict(row) for row in history],
        "ledger_usd": settle(world, len(history) - 1, action, corpus.answers),
    }


def replay(corpus, seed=42, scenario="cash", count=32, rules=Rules()):
    world = generate(corpus, seed, count, rules=rules)
    if scenario == "cash":
        policy = cash
    elif scenario in ("worked", "skip12"):
        world = worked_world(world)
        policy = worked if scenario == "worked" else lambda history: worked(history, skip=True)
    else:
        raise ValueError("unknown scenario")
    return {
        "seed": seed, "split": world.split, "boards": count, "scenario": scenario,
        "rules": asdict(rules), "generator": GENERATOR, "python": platform.python_version(),
        "corpus_sha256": {name: sha256(raw).hexdigest()
                          for name, raw in corpus.normalized().items()},
        **play(world, corpus, policy),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--boards", type=int, default=32)
    parser.add_argument("--scenario", choices=("cash", "worked", "skip12"), default="cash")
    args = parser.parse_args()
    try:
        corpus = prepare(check=True)
    except (OSError, ValueError) as error:
        parser.error(f"{error}. Prepare verified data with python -m scale.corpus")
    try:
        record = replay(corpus, args.seed, args.scenario, args.boards)
    except ValueError as error:
        parser.error(str(error))
    record["raw_sha256"] = {name: spec["sha256"] for name, spec in SOURCES.items()}
    print(json.dumps(record, sort_keys=True, indent=2, default=str))


if __name__ == "__main__":
    main()
