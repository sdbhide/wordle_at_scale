# Wordle at Scale infrastructure roadmap

Follow the five milestones in [roadmap.md](roadmap.md). The [research PRD](Wordle_at_Scale_PRD.md) defines the experiment. This guide covers where to run each step, what to save and how to decide whether faster hardware is worth using.

**Start on CPU. Try a Colab T4 at milestone 3. Reserve the A100 for measured bottlenecks.** No H100 upgrade is planned. These are starting choices. Record actual performance in the benchmark log below as the implementation evolves.

| Milestone | Codex cloud or local CPU | Colab Pro | Deliverable |
|---|---|---|---|
| 1. Replay | Build, test and verify the corpus | Skip | Reproducible game |
| 2. Strategies | Implement beliefs, allocation and planning | Optional timing trial for slow batched operations | Correct baselines and CPU timings |
| 3. Training | Generate a pilot dataset and verify exported models | Train matched models on T4 and test recovery | Frozen 32-board model and protocol |
| 4. Scaling | Schedule paired worlds, validate results and analyze | Run specialists and accelerated batches where faster | Paired results across six sizes |
| 5. Release | Rebuild figures, dashboards and replay | Retrain targeted-probe controls as needed | Reproducible public results |

## Working across machines

- Develop and review Python modules in Git. Use Codex cloud for focused changes and short tests. Use local Ubuntu for persistent caches, longer CPU jobs and the reference timing runs. Record the machine used for each measurement.
- Keep a single implementation of the rules and experiment logic. As training is added, expose device, seed, configuration, output directory and resume options through the same Python entry points on both machines. Keep Colab limited to setup, execution and file transfer.
- Keep the standard-library replay working. Add a separate pinned research environment as needed. Start with NumPy for arrays, PyTorch for training and Parquet for large tables. Consider Numba only for loops that profiling identifies as expensive.
- Commit source, small fixtures, configurations and seed manifests. Store generated caches, datasets and checkpoints outside Git. Keep a durable copy on local disk or Drive. Record hashes and retrieval instructions for released artifacts.

## 1. Make one game reproducible on CPU

**Available now.** From the repository root with Python 3.11 or newer, follow the [CPU example](README.md#run-the-cpu-example).

```sh
python3 -m venv --without-pip .venv
. .venv/bin/activate
python -m unittest tests.test_inputs tests.test_game -v
python -m scale.corpus
python -m scale.corpus --check
python -m unittest discover -v
python -m scale.replay --seed 42 > replay.json
python -m scale.replay --seed 42 > replay-again.json
cmp replay.json replay-again.json
python -m scale.replay --seed 42 --scenario worked
python -m scale.replay --seed 42 --scenario skip12
```

If downloads are unavailable, supply the pinned raw files with `python -m scale.corpus --local /path/to/raw-directory` as described in [data/README.md](data/README.md). Run the check and discovery again. Use a separate environment with pip for later research dependencies.

**Pass when** both replays match, corpus-dependent tests run without skips, and the worked and skip12 balances are $1,367.04 and $1,566.00 respectively. Record the commit, Python version and corpus hashes.

## 2. Establish the hand-designed strategies on CPU

The following steps are planned work. Implement each reference calculation before optimizing it.

1. **Cache feedback.** Encode a five-tile pattern as a base-3 integer from 0 to 242. Build a 12,972 × 2,315 byte array once, about 28.6 MiB. Key it by ordered word-list hashes and scorer version. Check sampled entries and repeated letters against the reference scorer.
2. **Compute beliefs.** Enumerate tiny dictionaries first. For full dictionaries, split the observed rows into truth and decoy assignments, at most 64 for six rows. Accumulate separate likelihood vectors and subtract the equal-word diagonal. Stream board batches to bound RAM. Match reference marginals within 1e-6 and verify clean elimination.
3. **Optimize wagers.** For independent boards, use dynamic programming over exact bet count and total stake units. With 5% increments the defaults give 13 × 31 cells per layer. Process each board once, carrying forward a skip or one legal stake. For exponential utility, accumulate log expected exponential factors using conditional independence. Apply financing and fees for each final exposure and count. Keep separate return and utility solutions and reconstruct the chosen wagers. Validate every count against exhaustive tiny cases. Recheck independence before reusing the method under correlated noise.
4. **Run the controls.** Compare cash, clean elimination, entropy and one-step lookahead on matched 32-board development worlds. Keep the planned 128 simulated continuations for lookahead. Time belief updates, shortlist construction, feature generation, allocation and inference separately.
5. **Profile CPU execution.** Start with one worker. Partition independent worlds by seed, share the read-only cache and increase workers until throughput stops improving or RAM becomes limiting. Check that changing worker count preserves outcomes.

**Pass when** the roadmap's ledger, count, permutation and posterior tests pass and a development run explains each stop or probe decision. Save the first CPU benchmark before porting any operation to a GPU.

## 3. Train and freeze the 32-board model

### A. Prepare data locally

1. Split world seeds and opening words into training, validation and sealed test sets before generating examples. Use only 32-board development games for model and hardware decisions before the freeze.
2. Branch from the same history and hidden world to compare stopping with buying a clue. Generate labels under both continuation policies. Save world, history, action and continuation IDs so paired examples stay together. Exclude hidden state from model inputs.
3. Write small, independently reproducible dataset shards. Record row counts, schema, hashes and generation settings. Run a small CPU training pass for both models and verify that a checkpoint reloads.
4. If generation dominates, benchmark batches of independent worlds on T4. Keep CPU generation if Python control flow, allocation or file access dominates. Training and generation can use different machines.

### B. Run the first Colab job

1. Commit the tested code and record the full commit SHA. Select a T4 if available. Clone the repository into runtime storage, check out that SHA and verify it with `git rev-parse HEAD`.
2. Install the pinned research dependencies, verify the corpus and run the same smoke tests. Record the actual device, PyTorch and CUDA versions. Confirm that the model and input tensors use the intended device.
3. Copy the current shard from durable storage to runtime disk and verify its hash. Train the deterministic and Bayesian scorers on matched examples. Check the 25,000-scalar limit including posterior scales. Start with FP32.
4. Save model, optimizer, scheduler if used, training step, data cursor, random generator states, configuration and dataset hash. Copy completed checkpoints to durable storage and verify the copy before marking it complete.
5. Start a fresh runtime and resume a short job. Check the next example IDs and compare the resumed loss and predictions with an uninterrupted run under a documented tolerance. Export weights, preprocessing and fixed posterior draws for CPU verification.

### C. Freeze before scaling

Compare CPU and GPU predictions using the same examples and saved draws. Check scores within a declared tolerance and inspect any change in actions near ties. Check for always passing, always probing or always using maximum leverage. Estimate paired variance and set final sample sizes. Freeze model hashes, preprocessing, shortlist, rules, stopping policy and analysis plan. Before this point, use synthetic arrays for larger memory tests without inspecting larger-game performance.

## 4. Run the paired scaling study

1. Generate each world once and take nested prefixes. Verify that a policy reading only the first 32 boards reproduces the original decisions and score.

| Boards | 32 | 64 | 128 | 256 | 512 | 1,024 |
|---|---:|---:|---:|---:|---:|---:|
| Candidate guesses in the primary comparison | 256 | 256 | 256 | 128 | 64 | 32 |

2. Keep the primary cap of 32,768 board–guess evaluations per decision. Run fixed widths of 32 and 256 separately as diagnostics. Change execution batch size freely while preserving candidate ordering, search budgets and random draws.
3. Reuse the frozen 32-board specialist. Train the other five specialists on the faster validated device. Start planning with five training seeds and 2,000 paired test worlds per size, subject to the pilot. At those counts, one policy evaluated across all seeds and sizes requires 60,000 episodes before additional controls.
4. Split jobs by configuration, model seed and world range. Save one result shard per job, with a unique key and checksum. Resume missing jobs only. Reject duplicates and check paired coverage before analysis.
5. For the fee and cap dashboard, hold histories and stopping times fixed within each risk scenario. Solve all feasible counts once with the common candidate pool, then rescore fees and filter by cap. Verify the default cell against a direct run. Recompute beliefs or allocations when assumptions change.
6. Aggregate on CPU. Bootstrap training runs and paired worlds while preserving prefixes across sizes. Keep performance timings separate from research outcomes.

**Pass when** all planned comparisons have complete paired records, the prefix check passes and the figures can be rebuilt from saved summaries.

## 5. Measure shared clues and publish

1. Retrain matched targeted-probe agents using the validated training workflow. Compare shared and targeted probes at 32 and 1,024 boards. Report held-out answers and noise shifts separately.
2. Build dashboards and research notes on CPU from saved summaries. Include latency, search work, model size and hardware alongside the research results.
3. From a fresh CPU checkout, verify the pinned inputs, replay a game and regenerate the scaling and shared-probe figures without retraining. Document where to obtain checkpoints, manifests and episode summaries.

## Benchmark log and hardware decisions

Use the same commit, seeds, inputs, precision and search work. Warm up each device, synchronize GPU work before stopping timers and repeat each measurement. Record median throughput and p95 decision latency. Measure end-to-end time including data transfer and checkpoint writes separately from kernel time.

| Commit / workload | Device / workers | Batch | Episodes or examples per second | p95 ms per decision | Peak RAM / VRAM | Elapsed time / Colab units |
|---|---|---:|---:|---:|---|---|
| Pending CPU pilot | | | | | | |

Estimate total runtime by dividing the number of episodes at each size by measured throughput for that size and policy, then summing across jobs. Compare Colab units per completed job as well as elapsed time.

- **Stay on CPU** when it meets the schedule or GPU transfer overhead erases the gain.
- **Try T4** for batched training, posterior updates or rollouts once CPU timings identify a bottleneck.
- **Try A100** if a useful batch exceeds T4 memory or T4 throughput misses the schedule. Repeat the same end-to-end trial and verify output agreement.
- **Reconsider H100** only if optimized A100 runs remain GPU-bound and the expected time savings justify the added cost. For slow Python loops, storage or idle GPUs, improve the pipeline first.

Update this log after each pilot. Record the chosen device, the measurement behind the choice and any change to the execution plan.
