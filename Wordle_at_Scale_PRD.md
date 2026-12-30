# Wordle at Scale

**Research PRD · v3 · Proposed experiment, no measured results**

*How many opportunities can a small Bayesian model handle?*

The base game has **32 simultaneous Wordle boards** and one bankroll. A single word buys clues on every board, but some clues lie. The player must decide when to stop investigating, which answers to back and how much to borrow. Train the generalist on exactly 32 boards and test on as many as 1,024. We hypothesize that learned probe selection may already beat hand-designed policies at 32. No crossover has been measured.

## 1. Two research questions

| Question | Comparison | Deliverable |
|---|---|---|
| How many bets should the agent place under given risk conditions? | Compare fixed counts from zero to the feasible maximum with adaptive selection on identical clues. Repeat at each board count with matched specialists. | Report the best fixed count for expected net return and for expected utility, how often the agent chooses each count and how performance changes with available opportunities. |
| Can a small Bayesian model generalize to 32× its training scale? | Freeze a generalist trained only on 32 boards. Compare with each matched specialist on the same episodes. | Plot the performance gap against scale, including the endpoint at 1,024 boards. |

**Portfolio figure.** Plot held-out mean net return and mean utility against exact bet count in separate panels for each risk setting. Add the adaptive policy as a reference line with uncertainty.

**Scaling figure.** Put board count on a log₂ axis and mean risk-adjusted score on the vertical axis. Draw the specialist, frozen generalist and cash curves with uncertainty bands. Mark the 32-board training point. Show the paired specialist-minus-generalist gap in a lower panel. Publish both experiments even if neither shows deterioration.

**Audience.** A technical reader should be able to explain the trade in one minute, reproduce a small benchmark on CPU and inspect the evidence for both conclusions without opening a training notebook.

## 2. The decision in one turn

Suppose LIGHT, MIGHT, NIGHT and RIGHT are equally likely. Under clean scoring, LEMON distinguishes all four. With unreliable tiles, the same guess may point to the wrong answer. The probe becomes more valuable if it also distinguishes candidates on other boards. Yet only a few wagers will fit in the portfolio.

For a $100 wager paying 2.5× gross, a 45% chance of success implies an expected profit of $12.50 before costs. At 35% the expected loss is $12.50. The model must decide whether another $10 clue would change the portfolio enough to justify its price. With a $1 transaction fee and no borrowing, those expected profits become +$11.50 and −$13.50. Simply reducing uncertainty on hundreds of boards could be worthless if the selected wagers stay the same.

## 3. Game contract

All money is simulated. These are starting values for a development pilot. Freeze a versioned rules file before confirmatory evaluation.

| Rule | Primary specification |
|---|---|
| Scale | Minimum and default N = 32. Benchmark N = 32, 64, 128, 256, 512 and 1,024. Smaller synthetic fixtures are for correctness tests only. |
| Corpus | Use the [local duplicate-aware scorer](scale/feedback.py) and a [versioned manifest](data/sources.json) of upstream word lists and checksums. Use 2,315 possible answers and 12,972 legal guesses. Draw true answers independently with replacement and keep them fixed throughout the game. Different boards may share an answer. |
| Start | $1,000 equity and one free uniformly random legal opener shared by every board. Reveal the payout and observed five-tile pattern per board. |
| Explore | Pay $10 once to play one legal word across all boards. Up to five paid probes. Repeating a word buys a fresh observation. |
| Exploit | Stop probing and simultaneously submit at most X wagers in the entire game (default 12), each on a distinct board with one named answer and stake. A guess during exploration never settles a wager. |
| Transaction fee | A = $1 per accepted positive stake, payable once at settlement whether the bet wins or loses. No charge for passing, evaluating alternatives or buying clues beyond the separate probe price. |
| Pass | Ignore any board for free or finish in cash. After probe five, wager or pass. There is no solve-all requirement. |
| Payout | Assign gross multipliers 1.2×, 1.6× or 2.5× with equal probability, independently of the answer and regime. Reveal before play. Correct stakes earn the multiplier including principal. Wrong stakes are lost. |
| Exposure | Stake in 5% increments of current equity, capped at 60% per board and 150% in total. Apply the same limits to every agent. |
| Funding | Borrow only the amount above equity for one settlement period. Pay 1% of borrowed principal. No interest on idle cash. |

**Configurable defaults.** Set `transaction_fee_cents` (A in cents, default 100) and `max_bets` (X, default 12) to nonnegative integers. Both are public before the opener. A $1 fee is 2% of the initial minimum stake. Twelve slots allow broader diversification than four while remaining below the unlevered exposure ceiling. These are pilot settings to test.

**Why one settlement?** It isolates the decision to stop investigating. It also makes the financing period unambiguous. Multi-turn positions, margin calls, market makers and moving answers are outside this experiment. Include an unlevered control at every scale.

### Ledger and objective

Let E be equity after probe fees, S the sum of stakes, D = max(0, S − E), and Iᵢ indicate a correct answer. For k accepted bets, deduct k × A in dollars at settlement. Fees do not affect the stake grid, gross exposure or borrowed principal. Settle once against the true words, regardless of observed colors.

- Raw terminal equity = E − S + Σᵢ sᵢ Rᵢ Iᵢ − 0.01 D − k × A.
- Record insolvency whenever raw equity ≤ 0. Report the full deficit even if the display rounds wealth to zero.
- Score each episode with u(r) = 1 − exp(−2r), where r = raw terminal equity / 1,000 − 1. Optimize the mean score. Cash before any paid clue scores zero. This concave utility remains defined for deficits. Check sensitivity to risk aversion 1 and 4.
- Example after two probes, E = $980. Two $588 wagers at 1.6× borrow $196. At A = $1, deduct $2 in transaction fees. If one wins, terminal equity is $740.84. If both lose, it is −$199.96.

Report mean and median raw returns, bottom-5% mean return, insolvency probability, gross exposure, probe costs, transaction fees and interest alongside utility. Never present synthetic returns as market performance.

### Choosing the number of bets

N counts available boards. X is the configured hard cap. The decision k counts distinct boards with positive stakes. At every possible stopping point, use only the observed history and the known rules.

With total exposure limit L expressed as a multiple of equity, the feasible maximum is **K = min(X, N, floor(L / 0.05))**. Compute in integer stake units to avoid rounding errors. At X = 12 the default K is 12. At X = 32 the exposure limit permits only 20 bets at 100% or 30 at 150%. A changes the economics of a bet without changing K.

1. For every integer k from 0 through K, choose boards, answers and legal stakes jointly. At k = 0 retain equity after fees. At k > 0 require exactly k nonzero stakes, each at least 5% of current equity. Keep the same exposure and funding rules across counts.
2. Score each portfolio under the posterior distribution of settlement outcomes. Optimize **expected net return** E[r] and **expected utility** E[u(r)] separately. Apply utility to each outcome before averaging. Include probe fees, transaction fees and borrowing interest once in each outcome before scoring. The two objectives may select different stakes even at the same k.
3. For each objective, take the highest score across counts, breaking exact ties toward fewer bets. Use the utility winner for the main agent’s stop value, rollout labels and settlement. Record both winners and the portfolio and predicted score for each count before revealing outcomes.

If k = K wins, report which constraints bind. Only a wider feasible range can establish whether more bets would improve the score.

## 4. What makes the observations difficult

Use a finite, auditable hidden-state model. First compute the true Wordle pattern, assigning greens before yellows and respecting repeated-letter counts. Each board independently draws a persistent hidden type.

| Type | Prior | Observation mechanism |
|---|---:|---|
| Reliable | 60% | Each tile independently changes to one of the other two colors uniformly with probability 0.01. |
| Noisy | 25% | Same rule with probability 0.18. |
| Deceptive | 15% | Draw a persistent distinct decoy from the answer pool. On each probe use the decoy's entire pattern with probability 0.40, otherwise use the truth. Then apply 0.01 tile noise. |

The decoy is a structured source of consistent errors. It can make repeated evidence misleading. Call it deception by a fixed rule. Reserve an adaptive opponent for a separate stress test.

**Stress tests.** Change one factor at a time after freezing the model. Increase decoy use to 0.60, correlate the decoy-use coin across blocks of eight boards, or let a simulator spend one decoy substitution on the first paid probe where true and decoy patterns differ on at least three tiles. Use truthful patterns with 0.01 tile noise on the remaining turns of this attack. Keep answers fixed. Separate distribution shifts from pure size transfer.

**Critical distinction.** A green row is evidence. Settlement uses the actual word. A solver that permanently eliminates every inconsistent answer can lose the truth on its first observation.

### Reproducing a world

The [reference generator](scale/world.py) uses independent Python MT19937 streams seeded from compact JSON arrays. The split and seed identify the world. Board numbers and draw labels key fixed answers, types, decoys and payouts. Turn zero is the free opener. Subsequent observations additionally key on the turn, lowercase query and draw label. Board count never enters the key. Repeating a query on a new turn gives a fresh draw. Only the visible observation history goes to the policy. Store the seed and ledger outside that history.

The demo uses all words and is excluded from evaluation. For pilot research splits, fixed shuffles partition legal openers into four disjoint groups for training, validation, primary test and secondary test. Reserve the first 10% of shuffled answer identities rounded down (231 words) for the secondary test. Sample truths and distinct decoys from the remaining 2,084 words in the first three splits and from the reserved pool in the secondary test. Keep all 2,315 candidates and all legal guesses available to the agent. Freeze the split manifests before training.

## 5. What Bayesian ML must earn

The mandatory research artifact is a compact Bayesian decision model. Whether it is necessary for good performance is an empirical question. Exact planning on tiny cases and strong non-neural controls protect against overclaiming.

### Belief update

Maintain a posterior over the true word, board type and decoy where applicable. Multiply by the likelihood of each observed row given the probe. For deceptive boards mix the two whole-row likelihoods before updating. Marginalize over hidden causes to get answer probabilities. Use log-space arithmetic.

Enumerate tiny dictionaries for correctness. At full scale use a mixture over possible truth/decoy assignments of the observed rows. Six rows give at most 64 assignments. Within each, accumulate separate likelihood vectors for true and decoy words and exclude equal pairs by subtracting the diagonal. This avoids storing a full word-pair matrix per board. Cache clean feedback as bytes, stream board batches and verify approximate pruning against the exact tiny reference.

### Learned action value

1. Encode each board with shared weights. Include top answer probability, runner-up gap, posterior entropy, type probabilities, payout, expected edge and features describing how a proposed word separates likely answers.
2. Pool across boards using means, maxima and fixed-size summaries over the top K wager candidates (use zeros for K = 0). Include A, X, K, L, equity, remaining probes and log board count. Shuffling board order must preserve the decision up to ties.
3. Score a fixed shortlist of candidate probes with a compact Bayesian neural network. Predict incremental expected terminal utility relative to settling now. Start with a variational Bayesian output layer and a deterministic shared encoder. Count every learned scalar, including posterior scales. Target ≤25,000 trainable scalars and report serialized bytes separately.
4. For settlement, rank wagers by posterior expected edge. Shortlist min(N, max(8, 2K)) boards, retaining enough for every count regardless of edge. Keep separate search beams by count and objective. For independent boards compute expected return by linearity. For expected utility write r = b + Σᵢ gᵢ Iᵢ where b = (E − S − 0.01 D − k × A) / 1,000 − 1 and gᵢ = sᵢ Rᵢ / 1,000. With success probabilities pᵢ, compute E[u] = 1 − exp(−2b) × ∏ᵢ (1 − pᵢ + pᵢ exp(−2gᵢ)). This avoids enumerating 2^k outcomes. Check against direct outcome enumeration for small k. Use joint simulations for correlated outcomes. Include cash. Check against exhaustive enumeration on tiny cases. Label results from the shortlist and beam search as approximate. Share this allocator across probe policies.
5. Average predicted gains across posterior weight samples. Probe only when the highest mean gain exceeds zero. Compare with one posterior weight draw per decision and a validation-tuned uncertainty penalty. Separate uncertainty about the network from uncertainty about the words.

**Training data.** Branch from simulated histories into immediate settlement and alternative probes. Continue with a documented one-step policy, then optionally refresh rollouts using the frozen previous policy. Pair outcomes using the same latent boards and reproducible random streams. Train on realized utility differences with a variational regression loss. These labels depend on the continuation policy. Compare at least two continuation policies. Never expose true words, regimes, decoys or future observations as input features.

## 6. Confirmatory experiment design

### Models and controls

| Agent | Purpose |
|---|---|
| Cash and clean Wordle elimination | Establish the zero score and expose sensitivity to contradictory clues. Define empty candidate sets as abstentions. |
| Entropy probe with validation-tuned stopping | Test whether reducing uncertainty alone is enough. |
| Bayesian one-step lookahead | Simulate each possible probe on the shortlist, then settle. This is the main algorithmic competitor. |
| Deterministic neural scorer | Match the Bayesian model's features, training histories and hidden widths. Add a parameter-matched control if budgets differ materially. |
| Frozen Bayesian generalist | Train and select exclusively at N = 32. Use the 32-board checkpoint as the matched specialist at that size. |
| Bayesian specialists | Train a fresh model at each larger N with the same architecture, training episode count and inference limits as the generalist. |
| Larger specialists | Repeat selected sizes with a 4× parameter allowance to diagnose capacity limits. Report additional compute. |

Freeze the generalist’s weights, preprocessing, shortlist rules, hyperparameters and stopping rule before viewing any larger-scale performance. Save the checkpoint hash. Updating within-game beliefs is allowed. Reset between games. Report training episodes, board observations and compute separately. Repeat key comparisons with matched board-observation budgets.

### Two resource settings

- **Primary, fixed decision work.** Budget 32,768 board–probe feature evaluations per decision, with up to 256 candidate words, and a fixed 128 simulated continuations for the lookahead control. For a full scan use min(256, floor(32,768 / N)) candidate words drawn from a seeded common ordering. Report belief updates, shortlist construction, settlement and inference latency separately. This caps search work only. Input processing still grows with N.
- **Diagnostic, constant search breadth.** Evaluate 256 candidates at every size. Repeat with the same 32 candidates at every size. If the peak disappears, attribute it cautiously to search breadth. Add a policy that always reads only the first 32 boards at every size and reuses the 32-board search budget. On nested worlds its decisions and score should match the base game exactly.

Generate nested worlds by taking prefixes of one seeded 1,024-board draw. Key observations by world, board, turn and query so execution order cannot alter results. Preserve the same opener, existing payouts and hidden states when adding boards. Ignoring additional boards is free. An unconstrained optimal decision-maker can reproduce the smaller policy. A measured peak belongs to a particular agent and resource setting.

### Bet count experiment

Use A = $1 and X = 12 for the main comparison. Start at N = 32 and repeat at each larger N. Cross decoy-use probability (`p_lie` = 0.40 or 0.60 **conditional on a deceptive board**) with total exposure caps of 100% or 150%. The primary game uses 0.40 and 150%. Hold type frequencies, tile noise, stake increments, per-board limits and financing rate fixed. Use matched latent worlds and common random draws. Give the allocator the scenario’s likelihood and limits. Keep the separate frozen-model stress test for unexpected changes.

Within each scenario, replay the same probe history and stopping time from the main policy for every settlement alternative. Settle all K + 1 fixed-count portfolios and the adaptive choice for each objective against the same true words. This isolates the value of choosing k after seeing the clues. A fixed zero bets after probing retains E, whereas immediate cash before any fees retains $1,000.

Select the best fixed k on validation separately for each objective, N and scenario. On held-out worlds report all K + 1 means, adaptive count frequencies, paired adaptive-minus-selected differences and the risk metrics in the ledger. Use the paired bootstrap below with simultaneous 95% intervals across count comparisons. Report uncertainty when counts cannot be distinguished. Grouping realized returns by the adaptive agent’s chosen k would confound bet count with clue quality.

**Sensitivity analysis.** On matched 32-board histories, cross A ∈ { $0, $0.50, $1, $2, $5 } with X ∈ {4, 8, 12, 20, 32} for each risk scenario. Include A = $0 and X = 4 as the original rules. Hold the probe sequence, stopping time and candidate ordering fixed across cells. Reuse a common candidate pool sized for the largest K and the same per-count search effort across the grid. At fixed k, the fee shifts every return equally, so exponential utility and mean return preserve portfolio rankings within that count. Rescore each count and reselect k before revealing answers. Run the primary benchmark with the same pool for direct comparison. Report any runs that also change probing separately.

The [dashboard](roadmap.md#sensitivity-dashboard) should distinguish a preference for fewer bets as A rises from an inability to place more bets when X or L binds. Show X and K together.

### Proposed research contribution

Compare a shared probe with a **targeted probe** that charges the same fee and reveals feedback on just one selected board. Keep the free opener, terminal allocation and horizon identical. Train matched agents under each rule. Include a targeted one-step baseline that optimizes both the board and the word.

Measure how the shared-minus-targeted score changes between 32 and 1,024 boards and whether the frozen model captures this change as well as the specialists. Record probe frequency and how often a clue changes the selected portfolio. This intervention directly tests the benefit of information that can be reused across opportunities. Check for ceiling effects with alternative payouts and higher noise.

## 7. Evidence and decision rules

- **Splits.** Separate training, validation and test world seeds and opening words. Use the same answer law across sizes for the main test. Run a second test with held-out true answer identities, keeping them in the legal candidate dictionary. Allow repeated draws within an episode. No test-driven tuning.
- **Replication.** Start with five training seeds and 2,000 paired test worlds per size. Use development variance to set the final sample size before testing. Bootstrap training runs and paired worlds, preserving complete board prefixes. Report 95% intervals and individual seed results. Boards in a game are dependent observations.
- **Best board count.** Select the best specialist size on validation. On test, show all sizes within 0.01 expected utility of the selected reference with simultaneous paired intervals. Claim an interior peak only with evidence of meaningful declines on both sides. Label ambiguous comparisons inconclusive. Report a boundary maximum if appropriate.
- **Transfer.** Primary endpoint is specialist minus generalist at 1,024. Declare practical transfer only if the upper 95% confidence bound is below 0.01 utility and the generalist demonstrably beats cash. Also report absolute scores and the full gap curve. Avoid ratios when the reference is near zero.
- **Bayesian value.** At 32 boards, report paired mean utility differences for the generalist minus each of the entropy policy, one-step Bayesian planner and deterministic generalist. Claim an advantage over both hand-designed policies only if simultaneous 95% lower bounds exceed zero for both contrasts. Repeat across larger sizes with simultaneous intervals across sizes and policies. An advantage at the minimum size cannot locate a crossover below or at 32. Publish uncertainty intervals even when a simpler policy wins. Show calibration of chosen wagers separately from all top-answer predictions using Brier scores and reliability plots.
- **Pilot safeguards.** Use training-size worlds to check for universal abstention, automatic maximum leverage, guaranteed wins or an always-probe policy. Tune costs and payouts there only. Freeze the tolerance, sample size, rules and analysis script together. A null result is valid.

## 8. Delivery plan

Follow the [implementation roadmap](roadmap.md) for dependencies and release checks.

| Milestone | Acceptance check |
|---|---|
| 1. CPU simulator | Implement local scoring tests and deterministic seeded replay. Verify repeated letters, misleading all-green clues, passing, invalid stakes, funding costs and the worked ledger. Replaying the same world and actions must reproduce the visible clues and final equity. |
| 2. Beliefs and controls | Match exact posterior marginals on small dictionaries to 1e-6. Recover clean elimination at zero noise. Verify prefix invariance and permutation handling. |
| 3. Small model | Train in Colab, resume from a checkpoint and reproduce frozen CPU predictions using identical posterior draws. Publish model size and inference costs. |
| 4. Scaling runs | Produce the bet count comparison, scaling curves, targeted-probe comparison, controls and uncertainty intervals from a versioned configuration. Separate measured results from assumptions. |
| 5. Public release | One repository with a short README, CPU demo, two research notes, environment specification, seed manifests, checkpoints, raw episode summaries and a script rebuilding the figures. Verify corpus redistribution terms before bundling data. |

**Reader demo.** Replay one seeded turn on 32 boards. Display A, X, K, the chosen k, total fees, all selected wagers, confidence, payout, cost of another clue and expected value of probing. Let the reader compare stopping with buying the clue under the same hidden world. At high N show a sortable summary with individual board drill-down.

## 9. Literature and limits

| Prior work | Relevance |
|---|---|
| [Reinforcement Learning Methods for Wordle](https://arxiv.org/abs/2211.10298) | Establishes a partially observable decision framework for Wordle and motivates rollout controls. |
| [Bandits with Costly Reward Observations](https://proceedings.mlr.press/v216/tucker23a.html) | Motivates separating the price of information from the reward for acting. |
| [From Bandits to Experts](https://mlanthology.org/neurips/2011/mannor2011neurips-bandits/) | Places observations about other actions in the broader literature on side information. |
| [Towards a Pretrained Model for Restless Bandits via Multi-arm Generalization](https://ijcai.org/proceedings/2024/36) | Provides precedent for learning across sets of opportunities. |
| [Set Transformer](https://proceedings.mlr.press/v97/lee19d.html) | Motivates a permutation-invariant architecture if simple pooling proves insufficient. |

The candidate contribution is a reproducible estimate of how **sharing one costly, unreliable observation across many opportunities changes the transfer gap under constrained portfolio selection**. This is a focused research hypothesis. A targeted literature scan cannot establish priority. The game simulates a decision problem with known ground truth. It provides no evidence of trading profitability in live markets.
