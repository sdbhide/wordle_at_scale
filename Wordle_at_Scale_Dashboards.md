# Wordle at Scale | Dashboard design and research refinements

This companion to the [PRD](Wordle_at_Scale_PRD.md) and [roadmap](roadmap.md) proposes two views of the same experiment. The PRD governs the game, training protocol and evidence thresholds. All results below are reporting specifications. No performance estimates are assumed.

## Scope

Keep the current simulator, hidden board types, persistent decoys, paid clues, wager rules and model budget. The shared Bayesian belief engine estimates answer probabilities. The learned policy decides whether another clue is worth its price and which word to try. The shared allocator selects answers, positions and stakes. This division makes it possible to isolate the contribution of learned information gathering.

Use one dashboard with two tabs. Link the [worked game](example-game.md) from both so a reader can see how a misleading clue affects a wager. Keep the default view on the primary experiment. Put diagnostics and robustness tests behind an expandable section. Label all returns as simulated.

## 1. Portfolio breadth | Quantitative research

**How many bets are worth placing, and what does the agent gain by choosing the count after seeing the clues?**

Start with 32 available boards (N), a $1 fee per bet (A), a 12-bet cap (X), 150% gross exposure and 40% decoy use conditional on a deceptive board. Default to expected utility. Let the reader switch to expected net return.

| Reading order | What to show |
|---|---|
| 1. Headline | Best fixed count selected on validation, its held-out score, and the paired gain from adapting the count with a 95% interval. |
| 2. Performance by count | Plot held-out mean score for every feasible exact count k, starting at zero. Mark the validation choice and show the adaptive policy as a horizontal reference. Use separate scales for utility and percentage returns. |
| 3. Adaptive choices | Show how often the agent chooses each k, including abstention. Let readers inspect exposure, fees and average return in the worst 5% of games. |
| 4. Sensitivity | At N = 32, show the roadmap’s fee-by-cap heatmap. Each cell gives the validation-selected fixed count. Selecting a cell opens its held-out comparison and uncertainty. |

Show the configured cap X beside the feasible maximum K. If the best count equals K, identify the binding constraint and say that a larger count remains untested. Label approximate allocation results. When multiple counts are statistically indistinguishable, show that uncertainty alongside the selected count.

**Keep the comparison fair.** Replay each exact count and the adaptive choice on identical histories and stopping times. Reoptimize stakes and board selection for each count. Grouping games by the count the agent happened to choose mixes clue quality with portfolio breadth. Distinguish passing after paid clues from keeping the original $1,000 before play.

## 2. Scaling beyond training | Machine learning research

**How closely does a frozen 32-board policy match a specialist at 1,024 boards under the same search budget?**

Keep all six sizes visible together — 32, 64, 128, 256, 512 and 1,024. Use the primary rules and fixed decision budget by default.

| Reading order | What to show |
|---|---|
| 1. Headline | At 1,024 boards, report specialist minus frozen mean utility, the paired 95% interval and whether the frozen model beats cash. Positive gaps favor the specialist. |
| 2. Absolute performance | Plot mean utility against N for the frozen model, size-specific specialists and cash. Add toggles for the one-step Bayesian planner, entropy policy and deterministic scorer. |
| 3. Transfer gap | Plot paired differences with intervals, a zero line and the 0.01 utility tolerance. At 32 boards both policies use the same checkpoint, so the gap is zero by construction. |
| 4. Computing cost | Show candidate words evaluated, actual board–guess evaluations, end-to-end latency, trainable scalars and serialized bytes. Offer the fixed-width runs as separate diagnostics. |

Apply the [PRD evidence rules](Wordle_at_Scale_PRD.md#7-evidence-and-decision-rules). Claim practical transfer only when the upper 95% confidence bound at 1,024 is below 0.01 and the frozen model demonstrably beats cash. If the interval crosses the tolerance, report uncertainty. A small gap can occur when both policies perform poorly.

The primary budget of 32,768 board–guess evaluations allows 256 candidate words at 32 boards and 32 at 1,024. Reading observations and updating beliefs still take work. Use the fixed-width comparisons to investigate whether a widening gap comes from narrower search. Keep changes in deception or answer pools separate from the size comparison.

## High-priority additions to the existing plan

### 1. Check the symmetry of the 40% and 60% scenarios

The PRD already includes both rates. Calling 60% a harder environment would be misleading. Under the current symmetric sampling of distinct truth and decoy words, swapping their roles and replacing p with 1 − p leaves the distribution of visible rows unchanged for a fixed sequence of guesses. The settlement answer changes under that swap.

For example, if two candidate words appear to explain a deceptive board, a known 40% rate favors the more frequent source as truth. A known 60% rate favors the less frequent source. At 50%, the rows alone cannot distinguish their roles under equal prior odds.

- Add a tiny-dictionary test that swaps truth and decoy and complements p. Check equal history likelihoods and the corresponding reversal of source roles.
- Label each run with both the simulator rate and the rate assumed by the belief engine. A disclosed change tests decisions under known rules. A surprise change tests robustness to a wrong assumption.
- Keep the planned 40% and 60% runs. If a maximum-ambiguity diagnostic is useful, add 50% as an exploratory case. Symmetry alone does not guarantee equal portfolio returns.

### 2. Separate two explanations for a change in performance

The PRD already calls for calibration and policy comparisons. Make them easy to connect. For the same run, display calibration for all top answers and for selected wagers alongside the utility difference between the learned policy and the one-step planner. A model can be well calibrated on average yet overconfident on the few boards it selects.

For a reproducible check, feed the same saved observation history to each policy with identical belief and allocation settings. Before requesting another clue, they should agree on the value of settling now, up to documented numerical tolerances and tie rules. Investigate discrepancies before interpreting a policy advantage.

### 3. Make each headline reproducible

Before large runs, define a shared export for both tabs. Each result should identify the run, code revision, rules, split, paired world, training seed, checkpoint, N, search setting, objective and scenario. Preserve the probe history identifier, chosen or fixed count, predicted score, realized utility, net return, exposure and cost breakdown. Store predictions before reveal and outcomes separately.

- Reject duplicate or unmatched comparison rows before computing paired differences. Report the number of paired worlds and training runs behind each interval.
- Rebuild both headline numbers from the exported records in a test. Preserve paired worlds and training runs in the bootstrap as specified in the PRD.
- Disable combinations without measured results. Display missing values as unavailable. A zero is a measured outcome.

## Release boundary

Keep the existing game mechanics and research questions. Defer new adversaries, time-varying regimes and source-specific deception models. Keep the cost of clues, leverage, downside and uncertainty visible. A Sharpe ratio is optional and can stay out of the headline view because simulated episodes have no defined calendar horizon. The study supports conclusions about decisions in this simulator only.
