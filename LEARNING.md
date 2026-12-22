# What I learned

## Phase 1: Kuhn poker + vanilla CFR

**What it does.** Kuhn poker: 3 cards (J<Q<K), each player antes 1, one bet of 1 allowed. CFR plays the game against itself many times. At every information set (what the player can see: own card + action history) it tracks how much it *regrets* not having played each action, and shifts toward actions with high regret. The *average* strategy over all iterations converges to a Nash equilibrium. Player 1's value at equilibrium is $-1/18$.

**Regret matching.** Let $v^\sigma(I,a)$ be the counterfactual value of taking $a$ at infoset $I$, and $v^\sigma(I)=\sum_a \sigma(I,a)\,v^\sigma(I,a)$. Counterfactual reach $\pi_{-i}^\sigma(I)$ is the product of the opponent's and chance's probabilities of reaching $I$. Instantaneous and cumulative regret:
$$r^t(I,a)=\pi_{-i}^{\sigma^t}(I)\,\big(v^{\sigma^t}(I,a)-v^{\sigma^t}(I)\big),\qquad R^T(I,a)=\sum_{t=1}^T r^t(I,a).$$
Next strategy (uniform if the denominator is 0, with $R^+=\max(R,0)$):
$$\sigma^{T+1}(I,a)=\frac{R^{T,+}(I,a)}{\sum_{b}R^{T,+}(I,b)}.$$

**Average strategy.** The current strategy $\sigma^t$ does not converge; the reach-weighted average does. Within one iteration $\sigma^t$ is frozen: an infoset reached under several deals uses the same $\sigma^t$ each time, and new regrets only affect $\sigma^{t+1}$.
$$\bar\sigma^T(I,a)=\frac{\sum_{t=1}^T \pi_i^{\sigma^t}(I)\,\sigma^t(I,a)}{\sum_{t=1}^T \pi_i^{\sigma^t}(I)}.$$
Average regret $R^T/T=O(1/\sqrt T)$, and in a two-player zero-sum game, if each player's average regret is $\le\varepsilon$ then $\bar\sigma$ is a $2\varepsilon$-Nash equilibrium.

**Kuhn equilibrium family.** P1 bets J with prob $\alpha\in[0,1/3]$, bets K with $3\alpha$, calls Q (after check-bet) with $\alpha+1/3$. P2 always bets/calls with K, bluffs J with 1/3 after a check, calls Q with 1/3. Game value is $-1/18$ for every $\alpha$. Our run: $\alpha\approx0.21$, value $-0.055555$ (`python scripts/run_kuhn_cfr.py`).

**Q&A**
1. *Why use the average strategy, not the current one?* Regret matching's current strategy can cycle around equilibrium and need not converge. The no-regret guarantee applies to the time-averaged strategy, which does converge in two-player zero-sum games.
2. *Why weight regret by opponent reach and chance, not own reach?* Counterfactual value asks "if I tried to reach this infoset, how good is action $a$?", so my own reach probability is set to 1. Only opponent and chance probabilities determine how often the infoset is really reached. The average strategy is instead weighted by my own reach, so rarely-reached infosets count less.
3. *Why does Kuhn have many equilibria, and how do you know the value is right?* P1 has a free parameter $\alpha$ (how often to bluff with J) that P2's best response cannot exploit, giving a one-parameter family. All members give value $-1/18$ because the minimax value of a zero-sum game is unique. We compute the value of the average strategy and compare to $-1/18$ (error $\sim10^{-6}$).

## Phase 2: Best response and exploitability

**What it does.** A best response (BR) to a fixed strategy $\sigma_{-i}$ is the strategy for player $i$ that maximizes its expected payoff against $\sigma_{-i}$. Exploitability measures how much a strategy profile loses to a perfect opponent; it is 0 exactly at a Nash equilibrium. It is the honest score for a solver: game value alone can look right for a bad strategy.

**Computing BR exactly.** Player $i$ may only condition on its own information set $I$. For each $I$, sum over all histories $h \in I$ the opponent-and-chance reach $\pi_{-i}^\sigma(h)$ times the value of each action, then pick the best action. Never use the opponent's hidden card to choose an action (that would be peeking and overstate BR). Bottom-up:
$$v_i^{BR}(I)=\max_{a}\sum_{h\in I}\pi_{-i}^{\sigma}(h)\,u_i(h,a),$$
where $u_i(h,a)$ is the continuation value after $a$ with $i$ playing BR below.

**Exploitability.** In a zero-sum game,
$$\mathrm{expl}(\sigma)=\tfrac12\Big(\max_{\sigma_1'}u_1(\sigma_1',\sigma_2)+\max_{\sigma_2'}u_2(\sigma_1,\sigma_2')\Big) \ge 0 .$$
Units: mbb/hand $=1000\cdot\mathrm{expl}/\text{big blind}$.

**Convergence bound.** Average regret $R^T_i/T \le \Delta\sqrt{|A|}/\sqrt{T}$ ($\Delta$ = payoff range), and the average profile is an $\varepsilon$-Nash with $\varepsilon \le (R_1^T+R_2^T)/T$, so
$$\mathrm{expl}(\bar\sigma^T)=O\big(1/\sqrt{T}\big),$$
a slope of $-1/2$ on a log-log plot. Measured on Kuhn: slope $-0.544$ for $T\ge 10^4$ (`analysis/results.md`).

**Q&A**
1. *Why is exploitability better than checking game value?* Game value only checks the profile's payoff against itself. A non-equilibrium profile can have the right value yet be badly beatable. Exploitability is the gain of a best-responding opponent, so it is 0 iff Nash.
2. *Why must best response aggregate over histories in an infoset?* The player cannot distinguish histories in the same infoset, so one action must serve all of them. Weight each history by opponent and chance reach, then maximize. Choosing per history would leak hidden information and overstate BR value.
3. *Why a slope near -1/2 on the log-log plot?* Regret matching gives $O(\sqrt{T})$ cumulative regret, so average regret and hence exploitability decay like $T^{-1/2}$. Observed rates can be slightly better; CFR+ is often faster still.

## Phase 3: CFR+

**What it does.** CFR+ is vanilla CFR with three changes: (1) regret matching+ floors cumulative regret at zero, (2) players are updated alternately, (3) the average strategy is weighted linearly in the iteration. Same tree walk, same per-iteration cost, far fewer iterations needed.

**The changes.**
$$R^{T,+}(I,a)=\max\big(R^{T-1,+}(I,a)+r^T(I,a),\,0\big),\qquad \sigma^{T+1}(I,a)=\frac{R^{T,+}(I,a)}{\sum_{a'}R^{T,+}(I,a')}$$
$$\bar\sigma^T(I,a)=\frac{\sum_{t=1}^T t\,\pi_i^{\sigma^t}(I)\,\sigma^t(I,a)}{\sum_{t=1}^T t\,\pi_i^{\sigma^t}(I)}$$

**Why faster.** Vanilla CFR lets an action with large negative regret stay buried: it needs many iterations of positive regret just to climb back to zero. Flooring at 0 lets an action recover as soon as it becomes good. Linear weights discount the early, bad iterates (weight $t$ vs $1$), so the average tracks recent, near-equilibrium strategies. Alternating updates make each player respond to the other's freshly updated strategy. The proven worst-case bound is still $O(1/\sqrt T)$; the speedup is empirical.

**Measured (Kuhn).** Iterations to exploitability $<10^{-3}$: vanilla 43080, CFR+ 130, speedup 331x (`analysis/results.md`, `analysis/kuhn_speedup.csv`). At 100k iters CFR+ exploitability is 2.14e-6 vs 6.76e-4 vanilla.

**Q&A**
1. *Why floor regrets at zero?* Negative regret only says an action was bad in the past. Keeping it delays that action's return when the opponent's strategy changes. Flooring discards stale history so play adapts fast.
2. *Why average with weight $t$?* Early iterates are far from equilibrium. Linear weighting shrinks their influence, so the average converges faster. We still evaluate the average, not the current strategy.
3. *Does CFR+ beat $O(1/\sqrt T)$ in theory?* No, the proven bound is the same. The gain is empirical (hundreds of times fewer iterations here), observed not guaranteed.

## Phase 4: Leduc poker + external-sampling MCCFR

**Leduc rules.** 6 cards (J, Q, K in 2 suits). Each player antes 1 and gets one private card. Round 1: bets/raises of 2, max 2 raises. Then one public card is dealt. Round 2: bets/raises of 4, max 2 raises. At showdown a pair (private rank = public rank) beats high card, otherwise higher rank wins; equal ranks split. 30 private deals, 4 board outcomes. Infoset key = own card rank + public card (if dealt) + betting history, so the opponent's card is never visible.

**Why MCCFR.** Vanilla CFR walks the whole tree every iteration. External sampling traverses all actions of the updating player $i$ but samples one action at each chance node and each opponent node from $\sigma_{-i}$. Iterations are far cheaper but noisier.

**Unbiased estimator.** Sampled terminal $z$ has probability $q(z)=\pi_{-i}^{\sigma}(z)\,\pi_c(z)$ (opponent and chance reach; player $i$'s own actions are not sampled). The sampled counterfactual value
$$\tilde v_i(I,a)=\sum_{z\in Q\cap Z_I}\frac{u_i(z)\,\pi_i^{\sigma}(z[I]\to z)}{q(z)},\qquad \mathbb{E}_Q[\tilde v_i(I,a)]=v_i^{\sigma}(I,a)$$
is unbiased because $q(z)$ cancels the $\pi_{-i}\pi_c$ factor in the true counterfactual value. Hence $\tilde r(I,a)=\tilde v_i(I,a)-\sum_{a'}\sigma(I,a')\tilde v_i(I,a')$ is an unbiased regret estimate, and the average strategy converges to Nash with expected exploitability $O(1/\sqrt T)$. The average strategy is accumulated at the opponent's nodes (where actions are sampled from $\sigma$), so no extra reach weighting is needed.

**Measured (Leduc, 140 s per solver).** CFR 12.2, CFR+ 0.015, MCCFR 10.5 mbb/hand (`analysis/results.md`). CFR+ wins on this small game; MCCFR runs 1.17M iterations vs 8k for CFR but they are noisy. MCCFR pays off when the tree is too big to traverse.

**Q&A**
1. *Why is the external-sampling estimate unbiased?* Each sampled terminal is divided by its sampling probability $\pi_{-i}\pi_c$, cancelling the opponent/chance reach in the counterfactual value, so the expectation equals the full-tree value.
2. *Why does CFR+ beat MCCFR on Leduc?* Leduc is small enough to traverse fully, so CFR+ iterations carry no sampling variance and the regret floor speeds convergence. MCCFR's edge is cost per iteration, which matters only for huge trees.
3. *Why must infoset keys hide the opponent card?* Keys must contain only what the player sees. Including the opponent card lets the solver peek, giving an invalid strategy whose exploitability looks artificially low.

## Phase 5: Bots, best response, mirrored matches

**What it does.** Four fixed Leduc bots (always-call, always-raise, tight, random) play 300k hands each against (a) the CFR+ equilibrium agent and (b) an exploiter that plays the exact best response to the bot. Each hand pair is the same deal played twice with seats swapped, so card luck cancels.

**Mirroring (variance reduction).** For pair $i$ with agent A's chips $a_i^{(0)}$ (seat 0) and $a_i^{(1)}$ (seat 1), the sample is $x_i=\tfrac12(a_i^{(0)}+a_i^{(1)})$. Both seatings share the deal, so the luck component of $a^{(0)}$ and $a^{(1)}$ is negatively correlated and $\operatorname{Var}(x_i)<\operatorname{Var}(a)$.

**95% CI.** With $n$ pairs, $\bar x=\tfrac1n\sum x_i$, $s^2=\tfrac1{n-1}\sum(x_i-\bar x)^2$:
$$\bar x\pm 1.96\,\frac{s}{\sqrt n}$$
Pairs are i.i.d. (hands within a pair are not), so the CI is computed over pair means. Normal approximation by the CLT. Units: mbb/hand = 1000 x chips (1 chip = ante = 1 bb).

**Measured.** Exploiter earns 697-2377 mbb/hand vs the bots; equilibrium earns 61-716. Every exact best-response/equilibrium EV lies inside its simulated 95% CI (`analysis/bot_matches.csv`, `analysis/results.md`).

**Q&A**
1. *Why mirror the hands?* The same cards are played from both seats, so the lucky-deal term cancels in the pair mean. Same accuracy needs far fewer hands.
2. *Why compute the CI over pairs, not hands?* The two hands of a pair share a deal and are correlated. Pair means are independent, so $s/\sqrt n$ over pairs is valid; over hands it would be too narrow.
3. *Why does equilibrium win less than the exploiter?* Equilibrium guarantees no expected loss (with seats alternating, since the game is symmetric over seats) but does not adapt to a bot's mistakes. The best response is tuned to one known bot, so it wins more against it but could lose to others.

## Phase 6: Adaptive agent (online opponent modeling, safe exploitation)

**What it does.** The agent watches the opponent's public actions, builds a model of the opponent's strategy, computes a best response to that model, and plays a blend of equilibrium and that best response. The model only uses what the agent sees (public betting history and board), never the opponent's hidden card.

**Opponent model.** For each public node $h$ (board + betting), count opponent actions $c_h(a)$, $n_h=\sum_a c_h(a)$. The opponent's card $x$ is hidden, so the counts only identify the *marginal* $\sum_x w_h(x)\,\sigma(a\mid x,h)$, where $w_h(x)$ is the distribution of the opponent's card over the observed deals at $h$:
$$w_h(x)\propto\sum_o \frac{n_{h,o}}{n_h}\,P(x,\text{board}\mid o)\,\pi_{\text{opp}}^{\hat\sigma}(x\to h)$$
($o$ = agent's own card, so card removal is included; $\pi_{\text{opp}}$ = opponent's reach under the model). The target marginal is a Dirichlet posterior mean with prior on the equilibrium marginal: $\hat p_h(a)=\frac{\alpha_0\sum_x w_h(x)\sigma^*(a\mid x,h)+c_h(a)}{\alpha_0+n_h}$. The model tilts equilibrium, $\hat\sigma(a\mid x,h)\propto\sigma^*_\epsilon(a\mid x,h)\,\lambda_h(a)$, with $\lambda_h$ fitted by iterative proportional fitting so the predicted marginal equals $\hat p_h$. This keeps equilibrium's card dependence. With no data $\hat\sigma=\sigma^*$.

*P6.5 bug found:* the first version set $\hat\sigma(a\mid x,h)$ to the pooled frequency for every $x$ (card-independent). Against an equilibrium opponent that model is wrong (real equilibrium play depends on the card), so the best response attacked weaknesses that did not exist and lost -170 mbb/hand at cap 1.0. After the fix, the cap 1.0 match result vs equilibrium is -0.8±27.2.

**Safe exploitation.** Let $\beta$ = best response to $\hat\sigma$. Play
$$\sigma=(1-w)\,\sigma^*+w\,\beta,\qquad w=\min\left(\text{cap},\frac{n}{n+K}\right)$$
$w$ grows with evidence $n$ and is capped. Both cap 1.0 (-0.8±27.2 mbb/hand vs equilibrium) and cap 0.2 (+6.8±24.4) break even against equilibrium (*corrected 2026-12-21:* this was called "safe", but the policy it ends with is highly exploitable by an opponent who knows it; see `RESULTS.md`, E9), and both beat equilibrium's winnings vs all four bots (`analysis/adaptive_matches.csv`). The cap still matters for model error, e.g. against an opponent that changes its strategy. Trade-off: higher $w$ = more profit vs weak bots, more loss vs a strong opponent.

**Q&A**
1. *Why center the prior on equilibrium?* With little data the agent should not overreact; it plays equilibrium (unexploitable) and only deviates as evidence accumulates.
2. *Why cap the exploitation weight?* A best response to a wrong model can be exploited. The cap bounds the worst-case loss at the price of lower profit vs weak bots.
3. *How do you know it doesn't cheat?* The model updates only from public history, the board and the agent's own card; the opponent's private card is never an input. `test_no_leakage_of_opponent_card` scrambles the opponent's card in the state passed to the agent and checks that every decision is unchanged.

## Phase 7: Terminal play mode

**What it does.** `python -m play.cli` lets a human play Kuhn or Leduc against the equilibrium bot. The bot samples its move from the stored average strategy and prints those probabilities, so you can see it mix. Seats alternate; a running chip total is shown. Input/output are injectable so tests script whole hands.

**Key math.** Bot plays $a\sim\bar\sigma(\cdot\mid I)$, $I$ = its info set (own card, board, public history only). Since $\bar\sigma$ is an approximate equilibrium, the human expects at most the game value of their seat: Kuhn $-\tfrac{1}{18}$ as player 1, $+\tfrac{1}{18}$ as player 2, about $0$ over alternating seats.

**Q&A**
1. *Why alternate seats?* Kuhn is asymmetric (P1 value $-1/18$, P2 $+1/18$). Alternating removes positional luck from the running total.
2. *Why show the bot probabilities?* Equilibrium play is mixed; printed $\bar\sigma$ shows why one bluff or call is not wrong and makes the bot auditable.
3. *Can the human beat it?* Not in expectation: exploitability is near 0, so gains over many hands are variance, not skill.

## Phase 9: Market-making card game

**What it does.** `games/market_making.py` is a small zero-sum game solved with CFR+. Cards 1..10 are dealt without replacement: MM card, taker card, one hidden card; the asset value is $V=$ sum of the three. The MM picks a quote (mid, spread) from a grid (mids 8..20 step 3, spreads 1/2/4), so bid $=m-s/2$, ask $=m+s/2$. The taker sees the quote and its own card (`taker_sees=1`), and buys, sells or passes. With prob. `noise_prob` (0.25 default) the taker is instead a noise trader who picks buy/sell/pass uniformly. Buy pays taker $V-\text{ask}$, sell pays taker $\text{bid}-V$, MM gets the negative.

**Why noise traders.** With only an informed zero-sum taker, the taker trades only when it has an edge, so MM's EV is at most 0 and its best response is the widest spread available (with an unbounded spread grid: no trade, EV 0; on our capped grid the informed taker still trades when its edge exceeds half the spread). Noise flow trades regardless of value and pays the spread, so MM can earn from it. All results use `noise_prob` > 0 and say so.

**Key math (Glosten-Milgrom).** A competitive MM sets
$$\text{ask}=\mathbb{E}[V\mid \text{taker buys}],\qquad \text{bid}=\mathbb{E}[V\mid \text{taker sells}].$$
A buy is evidence of a high taker card, so ask $>\mathbb{E}[V]$; a sell gives bid $<\mathbb{E}[V]$. The gap ask - bid is the *adverse-selection* cost: the MM loses to informed flow and recoups it from noise flow. Spread rises with the informed share of flow.

**What we observed (not what theory predicts).** In the CFR+ solution the MM picks the widest spread (4) in every configuration, so spread did *not* widen with `taker_sees`; it sits at the grid ceiling. Mids sit on coarse grid points (mostly 17) so they only weakly track $\mathbb{E}[V\mid\text{MM card}]$ (13..20). What does move: MM EV vs informed flow is 0 / -0.466 / -1.211 for `taker_sees` 0/1/2, vs noise flow +1.333 always, so adverse selection grows with taker information. In the 2-round variant the round-2 mid is higher after a buy than after a sell for every card, the Glosten-Milgrom direction. Numbers: `analysis/mm_game_*.csv`.

**Q&A**
1. *Why do you need noise traders?* Without them every trade is against an informed counterparty, so the MM's best quote is to not trade. Noise flow is the revenue that pays for adverse selection.
2. *What is adverse selection here?* Conditioning on "taker bought" shifts the posterior of $V$ up. An MM quoting $\mathbb{E}[V]$ loses on buys and sells to informed flow; widening the spread or shading the mid after a trade compensates.
3. *Your spread did not widen with taker information. Why?* The grid max (4) already gives the best EV in all configs, so the MM is at the ceiling; the effect shows up in trade rate (0.18 -> 0.51 -> 0.63) and MM EV vs informed flow instead. *Corrected 2026-12-21:* a wider grid does not change this. Noise traders in this game trade at any price, so at a fixed mid a wider spread always helps the maker. An interior spread needs price-sensitive noise flow. See `RESULTS.md`, E7.

## Phase 10: HU no-limit push/fold

**What it does.** Heads-up, blinds 0.5/1, effective stack $S$ BB. SB shoves or folds; BB facing a shove calls or folds. Hands grouped into 169 classes (13 pairs x6 combos, 78 suited x4, 78 offsuit x12). Equity table $eq[i][j]$ (SB class $i$ vs BB class $j$, ties = half) and joint weight $w[i][j]$ (number of non-conflicting combo pairs = card removal) are cached in `analysis/pushfold_equity.npz`. Per stack, vectorized CFR+ solves the 169-class game; the average strategy is reported.

**Math.** SB payoffs (BB): fold $-0.5$; shove and BB folds $+1$; shove and BB calls $S(2\,eq_{ij}-1)$. With SB shove prob. $x_i$ and BB call prob. $y_j$:
$$u_{SB}(x,y)=\sum_{i,j}\frac{w_{ij}}{W}\Big[x_i\big(y_j\,S(2eq_{ij}-1)+(1-y_j)\big)+(1-x_i)(-0.5)\Big],\quad W=\sum_{ij}w_{ij}.$$
Card removal: $w_{ij}\ne n_i n_j$ because e.g. AA vs AK share aces; weighting by non-conflicting combos is the right chance-node probability. Exploitability (BB/hand):
$$\varepsilon(x,y)=\tfrac12\Big[\max_{x'}u_{SB}(x',y)-\min_{y'}u_{SB}(x,y')\Big],$$
zero iff $(x,y)$ is a Nash equilibrium of this zero-sum game.

**Q&A**
1. *Why weight by $w_{ij}$?* Class pairs share cards, so the number of possible deals differs per pair (AA vs AA = 6 combo pairs, not 36). Ignoring it biases range-level EV.
2. *How do you know it is an equilibrium?* Best-response exploitability is below $10^{-6}$ BB at every stack (`analysis/pushfold_summary.csv`). It certifies the modeled game with Monte Carlo equities (max SE 0.0016), not "solved poker".
3. *Why do ranges widen as the stack shrinks?* A shove risks $S$ to win 1.5, so small $S$ means small risk for the same dead money; BB also gets better pot odds, so calls widen too. Observed: shove 100% at $S=1$, 40.3% at $S=20$.
