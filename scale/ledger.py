"""One simultaneous settlement. Decimal preserves fractional cents on debt."""

from dataclasses import dataclass
from decimal import Decimal

from .world import World


@dataclass(frozen=True)
class Bet:
    board: int
    answer: str
    percent: int


def settle(world: World, probes: int, bets: tuple[Bet, ...], answers):
    rules = world.rules
    if type(probes) is not int or not 0 <= probes <= rules.max_probes:
        raise ValueError("invalid probe count")
    if len(bets) > rules.max_count(len(world.boards)):
        raise ValueError("too many bets")
    seen = set()
    for bet in bets:
        if type(bet.board) is not int or not 1 <= bet.board <= len(world.boards):
            raise ValueError("invalid board number")
        if bet.board in seen:
            raise ValueError("duplicate board")
        seen.add(bet.board)
        if bet.answer not in answers:
            raise ValueError("unknown answer")
        if (type(bet.percent) is not int or not 0 < bet.percent <= rules.board_pct
                or bet.percent % rules.step_pct):
            raise ValueError("invalid stake")
    if sum(b.percent for b in bets) > rules.exposure_pct:
        raise ValueError("gross exposure exceeded")

    start = Decimal(rules.starting_cents) / 100
    probe_cost = Decimal(probes * rules.probe_cents) / 100
    equity = start - probe_cost
    stakes = [equity * bet.percent / 100 for bet in bets]
    total = sum(stakes, Decimal(0))
    debt = max(Decimal(0), total - equity)
    interest = debt * rules.interest_pct / 100
    fees = Decimal(len(bets) * rules.transaction_fee_cents) / 100
    gross = Decimal(0)
    entries = []
    for bet, stake in zip(bets, stakes):
        board = world.boards[bet.board - 1]
        win = bet.answer == board.answer
        paid = stake * board.payout_pct / 100 if win else Decimal(0)
        gross += paid
        entries.append(dict(board=bet.board, stake=stake, win=win, paid=paid))
    final = equity - total + gross - interest - fees
    return dict(start=start, probe_cost=probe_cost, equity=equity, k=len(bets),
                wagers=entries, staked=total, borrowed=debt, interest=interest,
                gross=gross, fees=fees, final=final, insolvent=final <= 0)
