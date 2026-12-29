# Wordle at Scale roadmap

The first deliverable is a reproducible **32-board game** that a reader can replay on CPU. The first research result is a paired comparison of learned and hand-designed decisions on that game. The final study tests how those decisions scale to 1,024 boards.

Use the [README](README.md) for the motivation and the [research PRD](Wordle_at_Scale_PRD.md) for the experiment contract. All milestones below are planned.

## 1. Make one game reproducible

- [ ] Pin the [original solver](https://github.com/sdbhide/objectively_smartest_wordle) revision, word lists and hashes. Check redistribution rights. Provide a download and verification script if the lists cannot be bundled.
- [ ] Put the PRD defaults in a versioned rules file. Start with 32 boards, the free opener and a cash-only agent. Add paid probes, hidden board types, decoys, wager validation and settlement in that order.
- [ ] Separate the agent’s observations from the simulator’s hidden state. Key random draws by world, board, turn and query. Save a replay with guesses, visible clues, fees, stakes and final equity.

**Ready when** a seeded replay produces the same ledger twice. Test repeated letters, misleading green rows, repeated probes, passing, invalid stakes and insolvency. Reproduce the [worked settlement](Wordle_at_Scale_PRD.md#ledger-and-objective) for both outcomes.

## 2. Establish the hand-designed strategies

- [ ] Enumerate truth, type and decoy on tiny test dictionaries. Compare the efficient posterior with this reference and check that clean observations recover ordinary Wordle elimination.
- [ ] Build the shared wager allocator, including cash. Compare its portfolio utility with exhaustive search on small fixtures and record any loss from pruning.
- [ ] Run clean elimination, entropy-based guessing and Bayesian one-step lookahead on identical 32-board development games. Log probe counts, changes to the final wagers, utility, downside risk and time per decision.

**Ready when** posterior marginals agree within 1e-6, board order leaves decisions unchanged up to ties, and the replay explains why a policy stopped or paid for another clue.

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
- [ ] Run the locked comparisons. Plot specialist, frozen model and cash scores, then the paired specialist-minus-frozen gap. Bootstrap runs and worlds together, preserving the shared boards across sizes.
- [ ] Repeat with fixed search widths of 32 and 256 guesses, no leverage and matched training observation budgets. Use larger specialists to investigate capacity limits. Report latency separately from search counts.

**Ready when** the [evidence rules](Wordle_at_Scale_PRD.md#7-evidence-and-decision-rules) support a conclusion for each question, including inconclusive results. Report whether the model wins at 32, which sizes perform best and whether the 1,024-board gap clears the transfer threshold. Continue the study even if a simpler strategy wins.

## 5. Measure the value of sharing a clue and publish

- [ ] Retrain matched agents with each paid guess revealing one selected board. Keep the $10 fee, free opener and wager rules fixed. Compare the shared-probe advantage at 32 and 1,024, including how often a clue changes the portfolio.
- [ ] Run held-out answers and altered noise mechanisms separately from size transfer. Report calibration, raw returns and losses alongside utility.
- [ ] Release a CPU replay, pinned environment, rules, seed manifests, checkpoints, episode summaries and figure-building script. Write one research note on opportunity count and one on transfer.

**Done when** a fresh checkout can replay the 32-board example and rebuild both the scaling figure and the shared-versus-targeted comparison from published data without retraining.
