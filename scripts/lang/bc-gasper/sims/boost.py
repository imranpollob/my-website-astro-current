"""The one-block ex ante reorg from ethereum.org's attack page, with and without proposer boost.

Each slot's committee is 100 equal votes. PROPOSER_SCORE_BOOST is 40 percent of one committee's
weight (consensus specs, fork-choice.md, at the time of writing).

Slot n+1: Mallory builds B and hides it with their own votes; honest voters see no block.
Slot n+2: an honest proposer publishes C. B and its votes appear at the same moment.
The slot n+2 honest voters back the heavier of B and C; Mallory's votes go to B.
Slot n+3: the boost is gone, and the heavier branch wins.
"""
COMMITTEE = 100
BOOST = COMMITTEE * 40 // 100


def attack(mallory, boost):
    honest = COMMITTEE - mallory
    b, c = mallory, 0  # votes from slot n+1 (honest ones went to the parent of both)
    seen_c = c + boost
    assert seen_c != b
    chose_c = seen_c > b
    b += mallory
    if chose_c:
        c += honest
    else:
        b += honest
    assert b != c
    return {"seen_b": mallory, "seen_c": seen_c, "b": b, "c": c, "winner": "B" if b > c else "C"}


assert BOOST == 40
assert attack(30, 0)["winner"] == "B"       # no boost: the honest block is thrown out
assert attack(30, BOOST)["winner"] == "C"   # with boost: the honest block stays
assert attack(34, BOOST)["winner"] == "B"   # over a third of each committee still wins
assert attack(33, BOOST)["winner"] == "C"

if __name__ == "__main__":
    for m, boost in [(30, 0), (30, BOOST), (34, BOOST)]:
        r = attack(m, boost)
        print(f"Mallory {m}, boost {boost}: at release B {r['seen_b']} vs C {r['seen_c']}; final B {r['b']} vs C {r['c']}; winner {r['winner']}")
