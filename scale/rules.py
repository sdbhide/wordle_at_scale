"""Public pilot rules. All percentages are in whole percentage points."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Rules:
    version: str = "pilot-v1"
    starting_cents: int = 100_000
    probe_cents: int = 1_000
    max_probes: int = 5
    transaction_fee_cents: int = 100
    max_bets: int = 12
    step_pct: int = 5
    board_pct: int = 60
    exposure_pct: int = 150
    interest_pct: int = 1
    payouts_pct: tuple[int, ...] = (120, 160, 250)
    reliable_pct: int = 60
    noisy_pct: int = 25
    noise_pct: int = 1
    high_noise_pct: int = 18
    decoy_pct: int = 40

    def __post_init__(self):
        for value in (self.max_bets, self.transaction_fee_cents, self.exposure_pct):
            if type(value) is not int or value < 0:
                raise ValueError("cap, fees and exposure must be nonnegative integers")
        if not 0 <= self.decoy_pct <= 100:
            raise ValueError("invalid decoy rate")

    def max_count(self, boards):
        return min(self.max_bets, boards, self.exposure_pct // self.step_pct)
