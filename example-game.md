# Would you trust five green tiles?

You start with **$1,000** and 32 boards. You can buy clues for all of them at once, then bet on up to 12 answers at $1 per bet. You can also walk away with whatever cash remains.

Follow three boards in this hand-built example. The other 29 receive every guess too. All amounts are simulated, and the choices illustrate the rules without claiming to be optimal.

🟩 means right letter, right place. 🟨 means right letter, wrong place. ⬛ means absent. Treat each tile as evidence because a board can give misleading clues.

## Turn 1 · Free opener · $1,000 left

The game randomly picks **LIGHT**. Each board also shows how much a winning bet returns, including the original stake.

| Board | Payout | L I G H T |
|---|---:|---|
| 3 | 1.6× | ⬛🟩🟩🟩🟩 |
| 12 | 2.5× | ⬛🟩🟩🟩🟩 |
| 27 | 1.6× | 🟩⬛⬛⬛⬛ |

Boards 3 and 12 look identical. Both could be **NIGHT**, **MIGHT**, **FIGHT** or **RIGHT**, among other possibilities. Board 12 pays more, but which word would you back?

You choose **LEMON**. It tests M and N on both promising boards while exploring the opening L on board 27.

## Turn 2 · Pay $10 for LEMON · $990 left

| Board | L E M O N | What changes |
|---|---|---|
| 3 | ⬛⬛⬛⬛🟨 | N belongs somewhere else. **NIGHT** now looks promising. |
| 12 | ⬛⬛⬛⬛⬛ | Neither M nor N appears. **FIGHT** and **RIGHT** still fit. |
| 27 | 🟩🟩🟩🟩🟩 | **LEMON** looks worth backing. |

The $10 bought 32 rows of feedback. You’ve earned **$0** so far. Even a perfect row pays only if you later wager on that word and it’s correct.

You spend another $10 to check **NIGHT** on board 3. The same guess will also test the apparent lack of an N on board 12.

## Turn 3 · Pay $10 for NIGHT · $980 left

| Board | N I G H T | What changes |
|---|---|---|
| 3 | 🟩🟩🟩🟩🟩 | All three rows support **NIGHT**. |
| 12 | 🟩🟩🟩🟩🟩 | Now N is green, even though LEMON showed it as absent. |
| 27 | 🟨⬛⬛⬛⬛ | The misplaced N fits **LEMON**. |

Would you put as much money on board 12 as on board 3? Both just showed five greens. Only one has a consistent history.

You could buy three more clues. You decide that another $10 is unlikely to change your two largest bets. You stop and take a smaller chance on board 12 because of its 2.5× payout. The same answer is allowed on multiple boards.

## Place all bets at once

Three bets illustrate one possible choice. The [research experiment](Wordle_at_Scale_PRD.md#bet-count-experiment) compares every feasible count from zero to the configured cap (12 here) using the clues available before the reveal.

Each 5% stake increment is now $49. You pass on the other 29 boards for free.

| Board | Answer | Share of $980 | Stake | Gross return if correct |
|---|---|---:|---:|---:|
| 3 | NIGHT | 50% | $490 | $784 |
| 12 | NIGHT | 20% | $196 | $490 |
| 27 | LEMON | 50% | $490 | $784 |
| **Total** | | **120%** | **$1,176** | **$2,058** |

Each bet is below the 60% limit, and the total is below the 150% limit. To place $1,176 in bets with $980, you borrow **$196**. The 1% interest costs **$1.96**. All available money is now staked. The transaction fees come out at settlement. Three bets cost $3 even if all three lose.

## Reveal and settlement

| Board | True answer | Result | Cash returned |
|---|---|---|---:|
| 3 | NIGHT | Win | $784 |
| 12 | FIGHT | Loss | $0 |
| 27 | LEMON | Win | $784 |

Board 12 used its decoy **NIGHT** on the last turn. The previous clue came from **FIGHT**, which contains none of the letters in LEMON. That explains the conflicting N. Settlement always uses the true answer.

| Cash movement | Balance |
|---|---:|
| Start | $1,000.00 |
| Pay for two clues | $980.00 |
| Borrow $196 | $1,176.00 |
| Place all three bets | $0.00 |
| Collect two winning payouts | $1,568.00 |
| Repay $196 plus $1.96 interest | $1,370.04 |
| Pay $1 for each of three bets | **$1,367.04** |

You finish **$367.04 ahead**. The clue fees are already in the balance, and the winning payouts already include the stakes.

**What if you had skipped board 12?** The other two bets would have used exactly $980. After two $1 fees you would have kept **$1,566.00**. Skipping the third bet saves $198.96 here, including the lost $196 stake, $1.96 interest and one $1 fee. If board 12 had really been NIGHT, the extra bet would instead have added $291.04 after interest and its fee. The model has to weigh those possibilities before seeing the answers.

[Back to the README](README.md) · [Game rules and scoring](Wordle_at_Scale_PRD.md#3-game-contract)
