# Wordle at Scale roadmap

The first deliverable is a reproducible **32-board game** that a reader can replay on CPU. The first research result is a paired comparison of learned and hand-designed decisions on that game. The final study tests how those decisions scale to 1,024 boards.

Use the [README](README.md) for the motivation and the [research PRD](Wordle_at_Scale_PRD.md) for the experiment contract. Checked items have local tests. The [CPU replay](README.md#run-the-cpu-example) is available now.

## Two research objectives

1. **How many bets should we place given the clues and risk limits?** Start with 32 available boards (N). Compare every feasible bet count k, including zero, under a configurable transaction fee A and hard cap X. Find the count that maximizes expected net return and the count that maximizes expected utility. Use utility for the main agent. Repeat across board counts to see how the available opportunities affect performance.
2. **Does the 32-board model transfer to 1,024 boards?** Freeze the model and compare it with specialists under the same constraints.

The [sample game](example-game.md) has N = 32, X = 12, A = $1 and k = 3. Its outcome alone cannot tell us whether three was the best choice before the reveal.

## 1. Make one game reproducible

- [x] Implement a local five-letter feedback scorer. Test exact matches, misplaced letters and repeated letters with fixed expected patterns.
- [x] Pin the two upstream word lists and their SHA-256 hashes. Build 2,315 answers and 12,972 legal guesses deterministically. Document [data sources and redistribution terms](data/README.md). Provide a download and verification command when the lists cannot be bundled.
- [x] Put the PRD defaults in a versioned rules file. Store A as nonnegative integer cents (default 100) and X as a nonnegative integer (default 12). Derive the [feasible count range](Wordle_at_Scale_PRD.md#choosing-the-number-of-bets) from the rules. Start with 32 boards, the free opener and a cash-only agent. Add paid probes, hidden board types, decoys, wager validation and settlement in that order.
- [x] Separate the agent’s observations from the simulator’s hidden state. Key random draws by world, board, turn and query. Save a replay with guesses, visible clues, A, X, k, probe costs, transaction fees, interest, stakes and final equity.

**Verification.** The [integration tests](tests/test_replay.py) compare full JSON records across separate CPU processes. The [game tests](tests/test_game.py) cover misleading green rows, repeated probes, prefix stability, passing, invalid stakes, insolvency and both [worked settlement](Wordle_at_Scale_PRD.md#ledger-and-objective) outcomes.

## 2. Establish the hand-designed strategies

- [ ] Enumerate truth, type and decoy on tiny test dictionaries. Compare the efficient posterior with this reference and check that clean observations recover ordinary Wordle elimination.
- [ ] Implement the [bet count comparison](Wordle_at_Scale_PRD.md#choosing-the-number-of-bets) before training. At each stop decision, optimize board selection, answers and stake sizes separately for each exact k and each objective. Include cash after fees. Feed the best expected utility across counts into the decision to stop or buy another clue.
- [ ] Test cash, interior and boundary winners. Accept a legal fifth and twelfth bet at default settings. Reject a thirteenth, duplicate boards and zero-sized bets. Test X = 0 and X = 32 with exposure limits of 100% and 150% (20 and 30 bets). Check that borrowing costs apply only above equity. Compare each count’s score with exhaustive search on small cases and record any loss from pruning.
- [ ] Charge k × A once at settlement, including on losses. Test A = 0 against the old X = 4 ledger. For identical stakes and answers, raising A by $1 must lower terminal equity by exactly k dollars without changing debt. At fixed clues, verify on exhaustive fixtures that raising A cannot increase the optimal count for either objective under the specified exponential utility and tie rule.
- [ ] Check that the two objectives can disagree. With $1,000, no fees yet, one board at 41% confidence paying 2.5× and all others certain losses, expected return favors one $600 bet. Under the primary utility function even the smallest $50 bet scores below cash, so the agent should choose zero.
- [x] Replay the sample ledger with two and three bets. Expect $1,566.00 and $1,367.04 respectively at A = $1, or $1,568.00 and $1,370.04 at A = $0. Hide the answers until all choices are logged. Changing hidden answers while keeping observations fixed must leave those choices unchanged.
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
- [ ] Run the [risk scenarios](Wordle_at_Scale_PRD.md#bet-count-experiment) on matched games. For each setting, publish the best fixed count for each objective, the frequencies of adaptive choices and the paired benefit of adapting. Include net returns, utility, downside and uncertainty. Flag winners at the feasible maximum and identify which limit binds.
- [ ] Run the locked comparisons. Plot specialist, frozen model and cash scores, then the paired specialist-minus-frozen gap. Bootstrap runs and worlds together, preserving the shared boards across sizes.
- [ ] Repeat with fixed search widths of 32 and 256 guesses, no leverage and matched training observation budgets. Use larger specialists to investigate capacity limits. Report latency separately from search counts.

**Ready when** the [evidence rules](Wordle_at_Scale_PRD.md#7-evidence-and-decision-rules) support a conclusion for each question, including inconclusive results. Report whether the model wins at 32, which sizes perform best and whether the 1,024-board gap clears the transfer threshold. Continue the study even if a simpler strategy wins.

### Sensitivity dashboard

- [ ] Sweep A over $0, $0.50, $1, $2 and $5 and X over 4, 8, 12, 20 and 32 using matched histories. Include the original free four-bet setting. Save the rules and seed IDs with each result.
- [ ] Add controls for N, deception, leverage and objective. Plot the best fixed k as a heatmap over A and X, with a separate view of adaptive count frequencies. Show net return, utility, transaction costs, downside and paired intervals by k for the selected cell. Mark infeasible counts and binding limits.
- [ ] Check that the default cell reproduces the published benchmark and that changing X above the exposure ceiling leaves the feasible set unchanged. Label any exploratory runs separately.

## 5. Measure the value of sharing a clue and publish

- [ ] Retrain matched agents with each paid guess revealing one selected board. Keep the $10 fee, free opener and wager rules fixed. Compare the shared-probe advantage at 32 and 1,024, including how often a clue changes the portfolio.
- [ ] Run held-out answers and altered noise mechanisms separately from size transfer. Report calibration, raw returns and losses alongside utility.
- [ ] Release a CPU replay, pinned environment, rules, seed manifests, checkpoints, episode summaries and figure-building script. Write one research note on bet count, risk and available opportunities and one on transfer.

**Done when** a fresh checkout can replay the 32-board example and rebuild both the scaling figure and the shared-versus-targeted comparison from published data without retraining.
