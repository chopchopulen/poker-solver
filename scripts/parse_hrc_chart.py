"""Turn a saved copy of https://www.holdemresources.net/hune into data/reference/hrc_hu_nash.csv (no-ante tables).
Usage: python scripts/parse_hrc_chart.py page.html
Columns: action (shove|call), hand, intervals of effective stack in BB where the hand is played ("lo-hi;lo-hi").
An upper end of "20+" means beyond the chart. Three shove cells hold footnotes with two intervals each."""
import csv
import re
import sys

HEADER = list("AKQJT98765432")


def cells(row):
    return [re.sub(r"<[^>]+>", "", c).strip() for c in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", row, re.S)]


def parse(html):
    tables = re.findall(r'<table class="table handgrid".*?</table>', html, re.S)[:2]  # no-ante pair comes first
    text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html))
    notes = {}
    for hand in ("63s", "53s", "43s"):  # first occurrence belongs to the first (no-ante) shove table
        hi, lo, top = re.search(hand + r": ([\d.]+) - ([\d.]+), ([\d.]+)", text).groups()
        notes[hand] = f"0-{top};{lo}-{hi}"
    out = []
    for action, title, table in zip(("shove", "call"), ("Pusher", "Caller"), tables):
        rows = [cells(r) for r in re.findall(r"<tr>(.*?)</tr>", table, re.S)]
        assert rows[0] == [title] and rows[1][1:] == HEADER and len(rows) == 15
        for i, row in enumerate(rows[2:]):
            assert row[0] == HEADER[i] and len(row) == 14
            for j, v in enumerate(row[1:]):
                hand = HEADER[min(i, j)] + HEADER[max(i, j)] + ("" if i == j else "s" if j > i else "o")
                out.append((action, hand, notes[hand] if "*" in v else f"0-{v}"))
    assert len(out) == 338
    return out


if __name__ == "__main__":
    rows = parse(open(sys.argv[1], encoding="utf-8").read())
    with open("data/reference/hrc_hu_nash.csv", "w", newline="") as f:
        f.write("# Source: HoldemResources.net, HeadsUp Push/Fold Nash Equilibrium, No Ante, "
                "https://www.holdemresources.net/hune (accessed 2026-12-21)\n")
        w = csv.writer(f)
        w.writerow(["action", "hand", "intervals_bb"])
        w.writerows(rows)
    print(f"{len(rows)} cells -> data/reference/hrc_hu_nash.csv")
