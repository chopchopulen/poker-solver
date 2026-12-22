"""Each game written straight from its rules as a list of endings (see oracle/sequence_form.py for the format).
Infoset names match games/*.infoset_key so strategies can be passed across; nothing else is shared."""
from itertools import permutations


def kuhn_outcomes():
    # history -> (player 0's moves, player 1's moves, chips at stake, who folded)
    endings = {"pp": (1, None), "pbp": (1, 0), "pbb": (2, None), "bp": (1, 1), "bb": (2, None)}
    for c0, c1 in permutations(range(3), 2):
        for h, (stake, folder) in endings.items():
            winner = 1 - folder if folder is not None else (0 if c0 > c1 else 1)
            s0 = [(f"{c0}", h[0])] + ([(f"{c0}{h[:2]}", h[2])] if len(h) == 3 else [])
            s1 = [(f"{c1}{h[0]}", h[1])]
            yield 1 / 6, tuple(s0), tuple(s1), stake if winner == 0 else -stake


# A Leduc betting round in full. Called/checked through: raises each player has matched.
CLOSED = {"cc": 0, "rc": 1, "crc": 1, "rrc": 2, "crrc": 2}
# Folded: (who folded, raises the folder had matched). The other player wins exactly the folder's money.
FOLDED = {"rf": (1, 0), "rrf": (0, 1), "crf": (0, 0), "crrf": (1, 1)}


def leduc_outcomes():
    def moves(player, card, board, before, line):
        return tuple((f"{card // 2}|{board}|{before}{line[:i]}", a) for i, a in enumerate(line) if i % 2 == player)

    for c0, c1 in permutations(range(6), 2):
        for line, (folder, matched) in FOLDED.items():
            lost = 1 + 2 * matched
            yield (1 / 30, moves(0, c0, "", "", line), moves(1, c1, "", "", line), lost if folder == 1 else -lost)
        for first, raises in CLOSED.items():
            pot = 1 + 2 * raises
            for b in set(range(6)) - {c0, c1}:
                rank = b // 2
                strength = [10 * (c // 2 == rank) + c // 2 for c in (c0, c1)]
                sign = (strength[0] > strength[1]) - (strength[0] < strength[1])
                for second in list(CLOSED) + list(FOLDED):
                    seqs = [moves(p, c, "", "", first) + moves(p, c, rank, first + "/", second)
                            for p, c in ((0, c0), (1, c1))]
                    if second in CLOSED:
                        u = sign * (pot + 4 * CLOSED[second])
                    else:
                        folder, matched = FOLDED[second]
                        u = (pot + 4 * matched) * (1 if folder == 1 else -1)
                    yield 1 / 120, seqs[0], seqs[1], u


def market_making_outcomes(deck, mids, spreads, sees, noise, rounds, second_quote_sees_fill=True):
    """second_quote_sees_fill=False forbids the maker from reacting to the first trade when quoting again."""
    quotes = [(m - s / 2, m + s / 2) for m in mids for s in spreads]
    n = deck * (deck - 1) * (deck - 2)

    def maker_gain(q, a, v):
        bid, ask = quotes[q]
        return ask - v if a == "b" else v - bid if a == "s" else 0.0

    for m, t, h in permutations(range(1, deck + 1), 3):
        v, who = m + t + h, f"T{t if sees >= 1 else '?'}|{h if sees >= 2 else '?'}"
        for q1 in range(len(quotes)):
            for a1 in "bsp":
                u1 = maker_gain(q1, a1, v)
                m1, t1 = ((f"M{m}", q1),), ((f"{who}|q{q1}", a1),)
                if rounds == 1:
                    if noise > 0:
                        yield noise / 3 / n, m1, (), u1
                    if noise < 1:
                        yield (1 - noise) / n, m1, t1, u1
                    continue
                seen = a1 if second_quote_sees_fill else "*"
                for q2 in range(len(quotes)):
                    m2 = m1 + ((f"M{m}|q{q1}|{seen}", q2),)
                    for a2 in "bsp":
                        u = u1 + maker_gain(q2, a2, v)
                        if noise > 0:
                            yield noise / 9 / n, m2, (), u
                        if noise < 1:
                            yield (1 - noise) / n, m2, t1 + ((f"{who}|q{q1}|{a1}|q{q2}", a2),), u
