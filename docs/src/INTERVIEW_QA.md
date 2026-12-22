# 25 interview questions, with answers

Numbers come from `results/*.json`. Say them roughly; know where they come from.

## The method
**1. Describe the project in a minute.**
I wrote equilibrium solvers for Kuhn poker, Leduc poker, short-stack push/fold hold'em and a small market-making game. Then I checked every answer against a linear program that finds the exact solution another way. After that I asked what the solutions say: how much simple rules lose, why a market maker should not quote its fair value, and what it costs to exploit a weak opponent.

**2. What is CFR, without jargon?**
Play the game against yourself many times. At every decision, track how much better each action would have done than what you played. Next time, choose actions in proportion to those positive regrets. The average of everything you played approaches an equilibrium.

**3. Why the average strategy and not the last one?**
The guarantee is about average regret, and it transfers to average strategies. The latest strategy can circle, as in rock-paper-scissors, where each side keeps chasing the other.

**4. Why does low regret mean equilibrium? Does that hold with three players?**
If each player's average regret is at most ε, no fixed strategy would have beaten what they played by more than ε. In a two-player zero-sum game, adding the two statements bounds what each could gain against the other's average strategy by 2ε. With three players or non-zero-sum payoffs the argument fails, and CFR has no such guarantee.

**5. What does CFR+ change, and how much does it help?**
It resets negative regrets to zero, alternates the players, and weights later iterations more. On Kuhn it reached 0.001 with {{convergence/kuhn_targets/0.001/node_ratio|.0f}} times less work. The iteration count says {{convergence/kuhn_targets/0.001/iter_ratio|.0f}} times, but each iteration walks the tree twice. At a target of 0.01 the factor is only {{convergence/kuhn_targets/0.01/node_ratio|.0f}}, so I would not quote one speedup.

**6. When would you use Monte Carlo CFR?**
When the game is too big to walk in full. On Leduc, MCCFR is ahead of plain CFR for the same number of nodes, most clearly early on. CFR+ overtakes it, since sampling noise keeps MCCFR to roughly a one-over-square-root rate.

**7. What is exploitability, and how do you compute it?**
The average of what a perfect opponent wins in each seat. The best reply must choose one action per information set, not per hidden card, so I sum over the hidden cards weighted by how likely they are given the opponent's play, and then maximise. Maximising card by card would let it peek and overstate the answer.

## Trusting the answer
**8. How do you know the solver is right?**
Three ways. Kuhn's value is known to be −1/18. For every game, a sequence-form linear program with separately written rules gives the same value; on Leduc they differ by {{ground_truth/games/leduc/abs_diff|.0e}}. And I planted six bugs to see whether the tests would notice. Each was caught.

**9. Why isn't low exploitability enough evidence?**
Because it is computed with the same game code. If I had a payoff wrong, the solver would solve the wrong game perfectly and report zero. The linear program has its own rules.

**10. What is the sequence form?**
Describe a strategy by the probability of each sequence of your own actions. Payoffs become linear in each player's variables, so the game is a linear program of about the size of the tree. The ordinary matrix form is exponentially bigger.

**11. If the linear program is exact, why bother with CFR?**
Scale. The program needs the whole constraint matrix in memory and a general solver. CFR needs one or two numbers per action and simple passes over the tree, and it can sample.

**12. Tell me about a bug you found.**
The dashboard steps through Kuhn iterations. The file behind it stored a reference to the regret array instead of a copy, so every step showed the final regrets. The check that the page matches the file passed, since both were wrong. Working out iteration 1 by hand exposed it. The lesson: checking that two things agree does not help when one was made from the other.

**13. How do you handle randomness?**
Fixed, listed seeds and standard errors across seeds. For the learning agent this matters more than usual: hands in one run depend on each other, so treating them as independent gives error bars that cannot be trusted.

## Push/fold
**14. How close are you to published ranges?**
{{pushfold_ranges/summary/agree_pct|.1f}}% of {{pushfold_ranges/summary/decisions|,d}} decisions match. The {{pushfold_ranges/summary/differ|d}} that differ are worth at most {{pushfold_ranges/summary/max_edge_of_disagreement|.3f}} big blinds. When I rebuilt my own equity table with new random boards, {{pushfold_noise/replicate_flip_count|d}} decisions moved, so noise alone would explain it.

**15. Does the shoving range always widen as stacks get shorter?**
In total yes, apart from small dips on a fine grid. Hand by hand, no. Hands like 43s drop out and come back. They live on the opponent folding, and shorter stacks make the opponent fold less. The published chart has this in its footnotes.

**16. How bad is "shove the top X%"?**
At 10 big blinds the best single cutoff loses {{pushfold_heuristics/rows/stack=10/best_top_x/vs_best|.3f}} big blinds per hand against a perfect opponent. Shoving everything loses {{pushfold_heuristics/rows/stack=10/shove/always_shove/vs_best|.3f}}. A good cutoff is close; it misses that small suited connected cards do better when called than their raw equity suggests.

**17. Is push/fold actually correct poker?**
It is the equilibrium of the game where those are the only actions. With very short stacks that restriction costs little. At 20 big blinds real players also make small raises, and I did not measure what the restriction costs.

## Market making
**18. Walk me through the maker's profit on one trade.**
Half the spread, plus how far the midpoint was from its fair value in the direction that helps, minus how far the true value was from fair value in the direction the taker traded. The last part is adverse selection. Against the informed taker it averages {{mm_matches/makers/equilibrium/informed/stats/adverse_per_trade|pm .2f}} per trade against a half-spread of {{mm_matches/makers/equilibrium/informed/stats/half_spread_per_trade/mean|.0f}}, so the maker loses on those trades. Against a random taker it is about zero.

**19. Why shouldn't a market maker quote its fair value?**
If the quote moves with its private information, others can read it. In my game, fair-value quoting loses {{mm_structure/signalling/fair_value/loss_vs_game_value|.3f}} per round in the worst case, and the same quote every time loses {{mm_structure/signalling/same_quote/loss_vs_game_value|.3f}}. The equilibrium mostly pools: nearly the same quote for most cards.

**20. Your maker always picks the widest spread. Isn't that a flaw?**
It is a property of the model. Noise traders trade at any price, so widening costs nothing. I checked {{mm_structure/spread_cases|d}} cases exactly, and narrower spreads never added value. For an interior spread, flow must fall as the spread widens, or makers must compete. That is the first thing I would add.

**21. How does this relate to Glosten-Milgrom?**
Same idea: trades carry information, uninformed flow pays for losses to informed flow, and quotes update after trades. There, competition pushes the maker's expected profit to zero and the spread comes out of that. Here one maker plays a zero-sum game against the flow, and the maker has private information too, which adds the signalling question.

**22. Does the maker manage inventory?**
No. It is risk neutral and every position settles at the true value, so inventory has no cost. In the two-round game its quote does move after a trade, but because it has learned something. In a setting where informed traders have an edge, that is worth {{mm_structure/second_quote/values/3/gain|.3f}} per game. With risk aversion you would get a separate inventory shift, as in Avellaneda-Stoikov.

## Exploiting opponents
**23. Why not always play the best reply to your model of the opponent?**
The model is wrong, and a best reply leans on its errors. At full cap my agent wins {{leduc_agents/adaptive/1.0/always_raise/mbb|pm .0f}} thousandths of a big blind per hand against a player who always raises, against {{leduc_agents/exact/always_raise/equilibrium|.0f}} for equilibrium. Its strategy can then be beaten for {{leduc_agents/adaptive/1.0/always_raise/exploitability|pm .0f}}. Capping the shift at a fifth cuts that exposure to {{leduc_agents/adaptive/0.2/always_raise/exploitability|pm .0f}}.

**24. The agent broke even against equilibrium. So is it safe?**
No, and an earlier version of my notes got this wrong. An equilibrium opponent does not punish mistakes, so the result says little. The exact worst case for the agent's strategy was {{leduc_agents/adaptive/1.0/equilibrium/exploitability|pm .0f}} per hand. A backtest against one counterparty is not a risk limit.

**25. What are the biggest limits, and what would you do next?**
The games are small. The market-making game has no price-sensitive customers, no competition and no risk aversion. I would add price-sensitive noise flow and see whether the spread becomes finite and grows with the taker's information, then replace the fixed cap with a bound on exploitability, so the agent takes only the risk it chooses.
