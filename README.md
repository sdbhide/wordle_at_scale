# wordle_at_scale
Can a Bayesian ML agent trained on a few simultaneous Wordle boards manage thousands? Investigating exploration–exploitation, information costs, leverage and zero-shot generalization.

This is trying to answer two questions using Wordle as the base game:
1. Is there an optimal number of simultaneous opportunities for a given model with a fixed number of constraints?
2. Can a small Bayesian model generalize to problems X times larger

Both are about researching exploration-exploitation trade-off in Bayesian ML.

Rules of the game:
1. Multiple Wordle boards
2. Financial incentive for solving one board is X, we can structure this per turn, reward is maximum for guessing in the fewest turns
3. Financial penalty is Y for missing a turn and Z for losing the board
4. You can borrow at leverage Z
5. The board can lie to you with a probability of p_lie

These can vary as the project progresses.

Applications in financial sector:
