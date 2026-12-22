"""Two blocks spreading over a small toy network: who hears which first?"""
import heapq
import math

POS = [(34, 112), (322, 176), (92, 54), (104, 164), (58, 238), (166, 100),
       (170, 210), (232, 44), (226, 140), (246, 236), (312, 76), (138, 258)]
LINKS = [(0, 2), (0, 3), (0, 4), (2, 5), (2, 7), (3, 5), (3, 6), (4, 11), (11, 6), (6, 9), (6, 8), (5, 7), (5, 8),
         (7, 10), (8, 10), (8, 1), (9, 1), (10, 1)]
MINER_A, MINER_B = 0, 1
B_FOUND = 0.3                                   # B is found a moment after A, before A reaches its miner


def arrivals(source, start):
    best, queue = {source: start}, [(start, source)]
    while queue:
        t, u = heapq.heappop(queue)
        for x, y in LINKS:
            if u in (x, y):
                v = y if u == x else x
                tv = t + math.dist(POS[u], POS[v]) / 100        # farther takes longer
                if tv < best.get(v, math.inf):
                    best[v] = tv
                    heapq.heappush(queue, (tv, v))
    return best


FROM_A, FROM_B = arrivals(MINER_A, 0.0), arrivals(MINER_B, B_FOUND)
FIRST = ["A" if FROM_A[n] <= FROM_B[n] else "B" for n in range(len(POS))]
WHEN = [min(FROM_A[n], FROM_B[n]) for n in range(len(POS))]
assert FROM_A[MINER_B] > B_FOUND and FIRST[MINER_B] == "B" and FIRST[MINER_A] == "A"
assert FIRST.count("A") == 7 and FIRST.count("B") == 5
if __name__ == "__main__":
    print(f"nodes {len(POS)} first A {FIRST.count('A')} first B {FIRST.count('B')}")
    print("first " + "".join(FIRST))
