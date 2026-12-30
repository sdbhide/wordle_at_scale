# Wordle at Scale roadmap

The first deliverable is a reproducible **32-board game** that a reader can replay on CPU. The first research result is a paired comparison of learned and hand-designed decisions on that game. The final study tests how those decisions scale to 1,024 boards.

Use the [README](README.md) for the motivation and the [research PRD](Wordle_at_Scale_PRD.md) for the experiment contract. All milestones below are planned.

## Two research objectives

1. **How many bets should we place given the clues and risk limits?** Start with 32 available boards (N). Compare exactly 0, 1, 2, 3 and 4 bets (k). Find the count that maximizes expected net return and the count that maximizes expected utility. Use utility for the main agent. Repeat across board counts to see how the available opportunities affect performance.
2. **Does the 32-board model transfer to 1,024 boards?** Freeze the model and compare it with specialists under the same constraints.

The [sample game](example-game.md) has N = 32, a cap of four and k = 3. Its outcome alone cannot tell us whether three was the best choice before the reveal.

## 1. Make one game reproducible

- [ ] Pin the [original solver](https://github.com/sdbhide/objectively_smartest_wordle) revision, word lists and hashes. Check redistribution rights. Provide a download and verification script if the lists cannot be bundled.
- [ ] Put the PRD defaults in a versioned rules file. Start with 32 boards, the free opener and a cash-only agent. Add paid probes, hidden board types, decoys, wager validation and settlement in that order.
- [ ] Separate the agent’s observations from the simulator’s hidden state. Key random draws by world, board, turn and query. Save a replay with guesses, visible clues, fees, stakes and final equity.

**Ready when** a seeded replay produces the same ledger twice. Test repeated letters, misleading green rows, repeated probes, passing, invalid stakes and insolvency. Reproduce the [worked settlement](Wordle_at_Scale_PRD.md#ledger-and-objective) for both outcomes.

## 2. Establish the hand-designed strategies

- [ ] Enumerate truth, type and decoy on tiny test dictionaries. Compare the efficient posterior with this reference and check that clean observations recover ordinary Wordle elimination.
- [ ] Implement the [bet count comparison](Wordle_at_Scale_PRD.md#choosing-the-number-of-bets) before training. At each stop decision, optimize board selection, answers and stake sizes separately for each exact k and each objective. Include cash after fees. Feed the best expected utility across counts into the decision to stop or buy another clue.
- [ ] Test fixtures where each count from zero through four wins. Reject duplicate boards, zero-sized bets and a fifth wager. Check that borrowing costs apply only above equity. Compare each count’s score with exhaustive search on small cases and record any loss from pruning.
- [ ] Check that the two objectives can disagree. With $1,000, no fees yet, one board at 41% confidence paying 2.5× and all others certain losses, expected return favors one $600 bet. Under the primary utility function even the smallest $50 bet scores below cash, so the agent should choose zero.
- [ ] Replay the sample ledger with two and three bets. Expect $1,568.00 and $1,370.04 respectively. Hide the answers until all choices are logged. Changing hidden answers while keeping observations fixed must leave those choices unchanged.
- [ ] Run clean elimination, entropy-based guessing and Bayesian one-step lookahead on identical 32-board development games. Log probe counts, changes to the final wagers, utility, downside risk and time per decision.

**Ready when** the allocator passes the count and ledger tests, posterior marginals agree within 1e-6, board order leaves decisions unchanged up to ties, and the replay explains why a policy stopped or paid for another clue.

## 3. Train and freeze the 32-board model

- [ ] Split world seeds and openers before generating training examples. On 32-board histories, compare settling immediately with buying a clue in the same hidden world. Generate labels with two continuation policies.
- [ ] Train the Bayesian scorer and a deterministic counterpart on matched histories. Check the 25,000-scalar limit, checkpoint recovery and CPU predictions with identical posterior draws.
- [ ] On 32-board development data, check for always passing, always probing or always taking maximum leverage. Estimate variance and finalize sample sizes. Freeze rules, analysis, preprocessing, shortlist, stopping policy and checkpoint hashes before examining larger games.

**Ready when** the frozen evaluation script can report paired utility differences against both hand-designed probe policies and the deterministic model. Keep the test set sealed until the protocol is fixed.

## 4. Run the paired scaling study

| Boards | 32 | 64 | 128 | 256 | 512 | 1,024 |
|---|---:|---:|---:|---:|---:|---:|
| Multiple of training size | 1× | 2× | 4× | 8× | 16× | 32× |
| Full-board candidate guesses per decision | 256 | 256 | 256 | 128 | 64 | 32 |

- [ ] Generate each size from the same 1,024-board world by keeping its first N boards. Verify that a policy reading only the first 32 reproduces its original decisions and score.
- [ ] Reuse the frozen model as the 32-board specialist. Train matched specialists at the five larger sizes. Select the reference size on validation data. Start planning with five training seeds and 2,000 paired test worlds per size, subject to the pilot variance estimate.
- [ ] Run the [risk scenarios](Wordle_at_Scale_PRD.md#bet-count-experiment) on matched games. For each setting, publish the best fixed count for each objective, the frequencies of adaptive choices and the paired benefit of adapting. Include net returns, utility, downside and uncertainty. Flag a win at four as a boundary result.
- [ ] Run the locked comparisons. Plot specialist, frozen model and cash scores, then the paired specialist-minus-frozen gap. Bootstrap runs and worlds together, preserving the shared boards across sizes.
- [ ] Repeat with fixed search widths of 32 and 256 guesses, no leverage and matched training observation budgets. Use larger specialists to investigate capacity limits. Report latency separately from search counts.

**Ready when** the [evidence rules](Wordle_at_Scale_PRD.md#7-evidence-and-decision-rules) support a conclusion for each question, including inconclusive results. Report whether the model wins at 32, which sizes perform best and whether the 1,024-board gap clears the transfer threshold. Continue the study even if a simpler strategy wins.

## 5. Measure the value of sharing a clue and publish

- [ ] Retrain matched agents with each paid guess revealing one selected board. Keep the $10 fee, free opener and wager rules fixed. Compare the shared-probe advantage at 32 and 1,024, including how often a clue changes the portfolio.
- [ ] Run held-out answers and altered noise mechanisms separately from size transfer. Report calibration, raw returns and losses alongside utility.
- [ ] Release a CPU replay, pinned environment, rules, seed manifests, checkpoints, episode summaries and figure-building script. Write one research note on bet count, risk and available opportunities and one on transfer.

**Done when** a fresh checkout can replay the 32-board example and rebuild both the scaling figure and the shared-versus-targeted comparison from published data without retraining.
