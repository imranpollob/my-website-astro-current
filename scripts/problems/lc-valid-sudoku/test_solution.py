import random
from solution import brute_force, remembered

OFFICIAL = [list(s) for s in ['53..7....','6..195...','.98....6.','8...6...3','4..8.3..1','7...2...6','.6....28.','...419..5','....8..79']]

def board(*entries):
    b = [['.'] * 9 for _ in range(9)]
    for r, c, v in entries:
        b[r][c] = v
    return b

def test_examples_and_edges():
    bad = [r[:] for r in OFFICIAL]
    bad[0][0] = '8'
    unsolvable = board(*[(0, c, str(c + 1)) for c in range(8)], (1, 8, '9'))
    cases = [(unsolvable, True), (OFFICIAL, True), (bad, False), (board(), True),
             (board((0,0,'4'), (0,8,'4')), False),
             (board((0,0,'4'), (8,0,'4')), False),
             (board((0,0,'4'), (1,1,'4')), False),
             (board((0,0,'4'), (3,3,'4')), True),
             (board((0,0,'4'), (0,3,'7'), (1,1,'4')), False)]
    for b, expected in cases:
        assert brute_force(b) == remembered(b) == expected

def test_random():
    rng = random.Random(36)
    for _ in range(2000):
        b = [[rng.choice('.........123456789') for _ in range(9)] for _ in range(9)]
        assert remembered(b) == brute_force(b)

def test_walk_prefixes():
    # Row-major walk: 4 at (0, 0), 7 at (0, 3), then 4 at (1, 1).
    prefixes = [board((0, 0, '4')), board((0, 0, '4'), (0, 3, '7')),
                board((0, 0, '4'), (0, 3, '7'), (1, 1, '4'))]
    assert [remembered(b) for b in prefixes] == [True, True, False]
    assert [brute_force(b) for b in prefixes] == [True, True, False]
