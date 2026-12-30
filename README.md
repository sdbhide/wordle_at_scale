# Wordle at Scale

With **32 simultaneous Wordle boards**, one guess buys clues on all 32, but you can back only four answers. When is another clue worth $10?

[Play through a sample game](example-game.md) to see how two $10 clues change the bets and why even five green tiles can lose money.

This proposed experiment studies exploration, risk and zero-shot generalization. We start at 32 because a learned Bayesian policy might already outperform hand-designed strategies at that scale. **That advantage is untested.** The first benchmark compares the learned policy with entropy-based guessing and a Bayesian planner that looks one move ahead. Both the planner and the learned policy can use the same beliefs about the answers.

## How a game works

1. Start with $1,000 in simulated equity. A free opening guess reveals a five-tile pattern on every board. Some boards occasionally report colors from a persistent decoy word.
2. Pay $10 per shared guess for up to five more guesses, or stop at any time.
3. Back one answer on each of up to four boards, or keep cash. A correct wager returns 1.2×, 1.6× or 2.5× the stake, as advertised on that board. A wrong wager loses the stake. Borrowing above equity costs 1% of the amount borrowed.

A clue that narrows the answer on 20 boards may still be worth little if none of them would make the final four. A clue that changes just one large wager can pay for itself.

## Research questions

### How many opportunities can the model use well under fixed constraints?

Each board is an opportunity. **Fixed constraints** means keeping the same limits and their numerical values as the number of boards grows. The agent still has $1,000, five paid guesses, four wager slots, a 60% exposure limit per board and a 150% total exposure limit. The model has at most 25,000 trainable scalars and can evaluate at most 32,768 board–guess pairs per decision.

For example, at 32 boards the agent can compare all 256 shortlisted guesses across every board. At 1,024 boards the same search budget covers only 32 guesses across every board. Reading the clues still takes more work as boards are added.

We train a same-size specialist at each scale and compare average risk-adjusted returns using the [PRD’s utility function](Wordle_at_Scale_PRD.md#ledger-and-objective). Extra boards can always be ignored. If performance peaks and falls, we’ll check whether narrower search explains the decline. A plateau or continued improvement is also a useful result.

### Can a model trained on 32 boards handle 1,024?

Train and select one model **only on 32 boards**. Freeze it and compare it with specialists on the same games at 32, 64, 128, 256, 512 and 1,024 boards. The largest game is **32× the training size**. The model can update its beliefs from clues during a game without retraining.

## Applications

| Decision | What one shared clue can reveal | What stays limited |
|---|---|---|
| Corporate bond selection | A credit desk can buy an industry report before choosing bonds. A revised demand forecast may change default estimates for several issuers at once. | Research budget, available capital and issuer exposure limits |
| Mortgage portfolio review | A lender can commission a regional property valuation update before deciding which loans warrant individual appraisals. The update may shift estimated collateral coverage across the region. | Appraisal budget and the number of loans staff can review this week |
| Factory maintenance | A plant can test a batch of lubricant used across many machines before choosing which machines to inspect during a shutdown. | Testing time, technicians and shutdown hours |

In each case, the practical question is whether buying information changes the chosen actions enough to justify its cost. The game gives us known answers for testing that decision. Its simulated returns do not establish trading performance.

See the [research PRD](Wordle_at_Scale_PRD.md) for rules and evidence standards and the [roadmap](roadmap.md) for implementation milestones.
