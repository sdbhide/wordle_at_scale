# Wordle at Scale

With **32 simultaneous Wordle boards**, one guess buys clues on all 32, and each bet costs $1. When is another clue worth $10, and how many bets are worth placing?

[Play through a sample game](example-game.md) to see how two $10 clues change the bets and why even five green tiles can lose money.

This proposed experiment studies exploration, risk and zero-shot generalization. We start at 32 because a learned Bayesian policy might already outperform hand-designed strategies at that scale. **That advantage is untested.** The first benchmark compares the learned policy with entropy-based guessing and a Bayesian planner that looks one move ahead. Both the planner and the learned policy can use the same beliefs about the answers.

## Run the CPU example

Use Python 3.11 or newer from the repository root. The scorer, corpus checks and replay use only the standard library. The commands below use a POSIX shell. Record the Python version when comparing replay files across machines.

```sh
python3 -m venv --without-pip .venv
. .venv/bin/activate
python -m unittest tests.test_inputs tests.test_game -v
python -m scale.corpus
python -m scale.corpus --check
python -m unittest discover -v
```

The first tests run without data. Setup downloads two pinned public files from cfreshman and verifies 2,315 answers and 12,972 legal guesses. For offline setup replace the download command with `python -m scale.corpus --local /path/to/raw-directory`. See [filenames, checksums and redistribution terms](data/README.md). After setup, all commands below work offline. Discovery includes two integration tests that skip when the cache directory is absent.

```sh
python -m scale.replay --seed 42 > replay.json
python -m scale.replay --seed 42 > replay-again.json
cmp replay.json replay-again.json
python -m scale.replay --seed 42 --scenario worked
python -m scale.replay --seed 42 --scenario skip12
```

| Scenario | Decision | Expected final equity |
|---|---|---:|
| Default | Open 32 boards with one free word, then pass | $1,000.00 |
| `worked` | Buy two clues and place the three [example bets](example-game.md) | $1,367.04 |
| `skip12` | Repeat those clues and omit board 12 | $1,566.00 |

Each JSON record includes the generator, seed, Python version, [pilot rules](scale/rules.py), corpus hashes, actions, visible rows and settlement. Read patterns from left to right with 0 for gray, 1 for yellow and 2 for green. Board numbers start at 1. Observations use cents for equity and percentages for gross payouts. The ledger uses exact decimal dollar strings. Compare `ledger_usd.final` for the balances above.

The cash demo samples the full corpus. The two worked scenarios fix the opener and script three boards for teaching. Their remaining boards use the seeded generator. Add `--boards 1024` to the cash command to inspect the same first 32 boards in a larger world. These replays check mechanics. Training, optimization and comparative scaling results are still [planned](roadmap.md).

## How a game works

1. Start with $1,000 in simulated equity. A free opening guess reveals a five-tile pattern on every board. Some boards occasionally report colors from a persistent decoy word.
2. Pay $10 per shared guess for up to five more guesses, or stop at any time.
3. Back one answer on each of up to 12 boards, or keep cash. Each bet incurs a $1 transaction fee at settlement, win or lose. A correct wager returns 1.2×, 1.6× or 2.5× the stake, as advertised on that board. A wrong wager loses the stake. Borrowing above equity costs 1% of the amount borrowed.

A clue that narrows the answer on 20 boards may still be worth little if none of them would change the portfolio. A clue that changes just one large wager can pay for itself.

## Research questions

### How many bets should the model place under fixed constraints?

The [sample game](example-game.md) offers **32 boards**, allows **up to 12 bets** and places **three**. Its transaction bill is $3. Before seeing the answers, it compares the best portfolio for each count. Which count maximizes expected return after fees and interest? Would a preference for avoiding large losses change that choice?

**A** is the flat fee per bet (default $1). **X** is the hard cap on bets per game (default 12). **k** is how many bets the agent chooses. A cap limits what the agent can do. A fee changes what is worth doing. For example, an extra bet with an expected profit of $0.75 before fees loses $0.25 on average after the fee, assuming no additional borrowing. Passing costs nothing.

We use expected utility for the main agent and separately test expected net return. We compare a fixed number of bets with letting the agent choose after seeing the clues, then repeat with different fees, bet caps, deception rates and leverage limits. The [bet count experiment](Wordle_at_Scale_PRD.md#bet-count-experiment) also tracks how performance changes as more boards become available.

#### What stays fixed as we add boards?

Each board is an opportunity. **Fixed constraints** means keeping the same limits and their numerical values as the number of boards grows. The agent still has $1,000, five paid guesses, a $1 fee per bet, a 12-bet cap, a 60% exposure limit per board and a 150% total exposure limit. The model has at most 25,000 trainable scalars and can evaluate at most 32,768 board–guess pairs per decision.

For example, at 32 boards the agent can compare all 256 shortlisted guesses across every board. At 1,024 boards the same search budget covers only 32 guesses across every board. Reading the clues still takes more work as boards are added.

We train a same-size specialist at each scale and compare average risk-adjusted returns using the [PRD’s utility function](Wordle_at_Scale_PRD.md#ledger-and-objective). Extra boards can always be ignored. If performance peaks and falls, we’ll check whether narrower search explains the decline. A plateau or continued improvement is also a useful result.

### Can a model trained on 32 boards handle 1,024?

Train and select one model **only on 32 boards**. Freeze it and compare it with specialists on the same games at 32, 64, 128, 256, 512 and 1,024 boards. The largest game is **32× the training size**. The model can update its beliefs from clues during a game without retraining.

## Applications

**Portfolio selection across equity and fixed income is the main inspiration for this game.** An investor can choose among stocks, government and corporate bonds, and derivatives such as equity options, Treasury futures and credit default swaps. Varying strikes, maturities and position sizes creates far more possible portfolios than anyone can evaluate. Leverage expands the exposure an investor can take, but it also magnifies losses. Capital, research time, margin and risk limits still constrain every decision.

Consider a company facing a refinancing deadline. Management says demand is strong, but a supplier reports a slowdown. A portfolio manager could buy the stock, buy the company’s bonds, use put options to hedge an existing equity position, or stay in cash. **Would an independent sales report change which trade to make, how large to make it, or whether to borrow?** One report can inform all of those decisions.

Markets are noisy and sometimes adversarial. A supplier may see only part of the business. A trader who stands to gain from a price move may deliberately circulate a misleading rumor. Three headlines repeating that rumor can look like three independent confirmations.

The game simplifies this problem. Each board represents an opportunity, each $10 guess buys information across the whole portfolio, and a recurring decoy can make a false signal look convincing. Even with 1,024 boards, the agent can back at most 12 answers under the default rules. It must decide when it knows enough to act, how much to risk and when to pass.

The game uses fixed payouts and rule-based deception. Real markets have changing prices and strategic participants. Simulated returns do not establish trading performance.

See the [research PRD](Wordle_at_Scale_PRD.md) for rules and evidence standards and the [roadmap](roadmap.md) for implementation milestones.
