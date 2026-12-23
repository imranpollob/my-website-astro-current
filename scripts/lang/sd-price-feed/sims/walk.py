"""One bad second through the final design: D is wild, E is silent past the timeout."""
from _facts import BEFORE_CENTS, MIN_SOURCES, THRESHOLD_BP, TIMEOUT_S, median, money

PRICE = {"A": 10014, "B": 10018, "C": 10022, "D": 15000, "E": 10000}   # E's last price is old
QUIET = {"A": 0.2, "B": 0.4, "C": 0.1, "D": 0.3, "E": 3.5}             # seconds since each last sent
LAST_SENT = BEFORE_CENTS

fresh = [k for k in PRICE if QUIET[k] < TIMEOUT_S]
assert fresh == ["A", "B", "C", "D"] and len(fresh) >= MIN_SOURCES
med = median([PRICE[k] for k in fresh])
assert med == 10020
assert median([PRICE[k] for k in "ABC"]) == 10018      # D, one vote, moves the median by two cents
moved_bp = abs(med - LAST_SENT) * 10_000 / LAST_SENT
assert moved_bp == 20 > THRESHOLD_BP
print("prices " + " ".join(f"{k} {money(v)}" for k, v in PRICE.items()))
print(f"fresh {len(fresh)}")
print(f"median {money(int(med))}")
print(f"last sent {money(LAST_SENT)} moved {moved_bp / 100:.2f} percent, threshold {THRESHOLD_BP / 100:.2f}")
