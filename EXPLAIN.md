<!-- Generated from docs/src/EXPLAIN.md by scripts/build_docs.py. Edit the source, not this file. -->
# How it works, in plain language

For a reader who is comfortable with maths and has not seen this code. Numbers are filled in from `results/*.json` by `python -m scripts.build_docs`.

## 1. The question
In a game with hidden information, the right action in one situation depends on how you would have played in others. If you never bluff, your bets give your hand away. So we look for a whole strategy, not a move.

The target is a **Nash equilibrium**: a pair of strategies where neither player can gain by changing theirs alone. In a two-player zero-sum game this has a strong meaning. Every equilibrium gives player 1 the same average result, the **value of the game**, and playing an equilibrium strategy guarantees you at least your side of that value against anyone.

**Exploitability** measures how far we are from it. Fix the strategies, let each player in turn switch to a perfect reply, and average what the two replies win. It is zero exactly at equilibrium. All exploitability figures here come from an exact calculation over the whole game, not from sampled play.

An **information set** is everything a player knows when it acts: its own card and the public history. A strategy gives one probability distribution per information set. It cannot depend on the opponent's card, and most bugs in this kind of code are ways of letting it.

## 2. The games
- **Kuhn poker.** Three cards, one each, one possible bet. Its value to player 1 is −1/18 on paper, so it is a good first test.
- **Leduc poker.** Six cards, two betting rounds, one shared card. 288 information sets.
- **Push/fold.** Heads-up hold'em with short stacks. The small blind goes all in or folds; the big blind calls or folds. There are 169 kinds of starting hand.
- **Market making.** Three cards from 1 to 10 sum to V, the value of an asset. The maker sees one card and posts a bid and an ask. The taker sees another card and buys, sells or passes. The third card is hidden. In the full game some of the flow is noise: traders who buy or sell at random.

## 3. Counterfactual regret minimization (CFR)
**Regret** for an action is how much better you would have done by always choosing it instead of what you played. CFR keeps a running total for every action at every information set, weighted by how likely the opponent and the deck were to bring you there.

**Regret matching** turns totals into a strategy: ignore negative ones and play the rest in proportion. If nothing is positive, play evenly.

The **average** of all the strategies played converges to equilibrium. The latest one need not. The proof in one line: regret matching keeps average regret shrinking like one over the square root of the number of iterations, and in a two-player zero-sum game, if both players have average regret at most ε, their average strategies are within 2ε of equilibrium.

*Worked example, Kuhn, first iteration.* Everyone starts at 50/50. With the jack, betting wins 1 if player 2 folds and loses 2 if called: −1/2. Checking loses 1 if player 2 checks. If player 2 bets, folding loses 1 and calling loses 2. That averages to −5/4. The mix is worth −7/8, so betting has regret +3/8 and checking −3/8. The next iteration bets the jack every time. The bluff is discovered at once, overdone, and then corrected as player 2 learns to call. You can step through this on the "How CFR works" page.

Three versions:
- **CFR** updates everything on each pass.
- **CFR+** resets negative totals to zero, updates the players in turn, and gives later iterations more weight. An action that was bad early can come back quickly.
- **MCCFR** samples the cards and the opponent's actions, so each pass is cheap and noisy.

**Result.** On Kuhn, CFR+ first gets under 0.001 with 331 times fewer iterations. One CFR+ iteration walks the tree twice, so the honest saving is 166 times. It depends on the target: at 0.01 it is 9 times. On Leduc after the same number of nodes, about 3e+07, CFR is at 2.2e-02 and CFR+ at 1.2e-04.

## 4. How we know the answers are right
A solver that measures its own exploitability can be wrong twice in the same way: a mistake in the rules would affect both. So `oracle/` computes each answer by a different route.

A zero-sum game can be written as a linear program. The trick is to describe a strategy by the probability of each *sequence* of a player's own actions instead of each action. Payoffs are then linear in each player's variables, and the program stays about as big as the game (the **sequence form**). The oracle has its own copy of the rules, written separately as lists of outcomes, and a standard solver finds the exact value.

| Game | Exact | CFR+ | Difference |
|---|---|---|---|
| Kuhn | -0.055556 | -0.055556 | 3.6e-09 |
| Leduc | -0.085606 | -0.085600 | 6.4e-06 |
| Market making, 1 round | -0.016117 | -0.017368 | 1.3e-03 |
| Market making, 2 rounds | 0.666667 | 0.664174 | 2.5e-03 |

The market-making gaps are larger because those runs were stopped after fewer iterations. The bugs we planted on purpose, six of them, were each caught by at least one test.

One input is shared: the push/fold program uses the same simulated equity table as the solver. It checks the solving, not the table. Section 5 checks the table.

## 5. Push/fold
The equity of each hand against each other hand comes from random boards. Given that table, the game is one large matrix problem, solved by CFR+. Holding an ace makes it less likely that the opponent has one, and the hand-pair weights account for that.

**Against a published chart.** From 5 to 20 big blinds, 22 of 5,408 decisions differ from the HoldemResources chart. None is worth more than 0.017 big blinds. We rebuilt the equity table from new random boards at the same size and compared it with our own first answer: 26 decisions changed. The chart is as close to us as we are to ourselves.

**Ranges that shrink.** You might expect a hand worth shoving at some stack to be worth shoving at every shorter one. For 43s, 53s and 63s that is false, and the chart's footnotes agree. These hands win mostly when the opponent folds. As stacks shorten the opponent folds less, so they drop out. Shorter still, folding away the blind costs so much relative to the stack that nearly everything comes back.

**Simple rules.** At 10 big blinds, always shoving costs 0.330 big blinds per hand against someone who knows you do it. The best single cutoff, the top 56% of hands, costs 0.011.

## 6. Market making
**Where profit comes from.** Let F be the maker's fair value, the average of V given its card, and d be +1 when the taker buys and −1 when it sells. Then on every trade

> profit = half the spread + d × (quote midpoint − F) − d × (V − F)

The three parts are the spread earned, the choice to quote away from fair value, and **adverse selection**: the taker tends to buy when V is above F. This is an identity, so it holds on every single trade, and a test checks that. It also equals cash plus inventory marked at V.

**Against four takers** (20 seeds, 5,000 rounds each, no noise flow):

| Taker | Profit per round | Adverse selection per trade |
|---|---|---|
| Random | +1.322 ± 0.010 | 0.02 ± 0.01 |
| Informed | -0.461 ± 0.007 | 3.18 ± 0.01 |
| Insider, sees two cards | -1.225 ± 0.010 | 4.57 ± 0.01 |
| Adaptive, learns as it goes | -0.459 ± 0.007 | 3.22 ± 0.01 |

The maker loses to anyone with information. It must always quote, its spread is capped, and there is no noise flow in these matches to pay for the losses.

**The quote is a signal.** A maker who quotes around fair value shows its card. In the worst case that costs 0.107 per round. Quoting the same price whatever the card costs 0.017. The solver sits in between, close to the constant quote, and costs 0.00006.

**The spread is always the widest.** Noise traders here trade at any price, so a wider spread earns more from them and leaves informed traders less to take. Allowing narrower spreads never helped in 18 cases.

**Reacting to a trade.** In the two-round game the maker can move its second quote after seeing the first trade. At the original settings that is worth exactly nothing, because informed traders never have an edge and a trade carries no news. With ten cards and a spread of 4 it is worth 0.349 per game. This is learning, not fear of inventory: players here do not mind risk.

## 7. Exploiting weak opponents
Equilibrium is safe but does not go looking for mistakes. The adaptive agent counts the opponent's public actions, fits a model that starts from equilibrium, and mixes in the best reply to that model. A **cap** limits the share of that reply.

Against a player who always calls, equilibrium wins 633 thousandths of a big blind per hand, the adaptive agent at full cap 1278 ± 11, and the best possible is 1467. The price: an opponent who knew the agent's new strategy could take 2782 ± 8 per hand.

The less obvious result is against an equilibrium opponent. The agent about breaks even, yet its strategy at that point could be beaten for 3308 ± 108. A best reply to an almost-balanced model is an extreme strategy, picked by small errors in the model. An equilibrium opponent does not punish it, so the match result hides the risk.

## 8. Error bars
Anything random is run from a fixed list of seeds and reported as mean ± standard error across seeds. Seeds are the unit because hands within one run of a learning agent are not independent. Values from the linear program and best replies are exact up to numerical tolerance and have no error bar.
