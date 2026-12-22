"""The whitepaper's attacker table (section 11), reproduced and asserted row by row."""
from _pow import catch_up

TABLE = {
    0.1: {0: "1.0000000", 1: "0.2045873", 2: "0.0509779", 3: "0.0131722", 4: "0.0034552", 5: "0.0009137",
          6: "0.0002428", 7: "0.0000647", 8: "0.0000173", 9: "0.0000046", 10: "0.0000012"},
    0.3: {0: "1.0000000", 5: "0.1773523", 10: "0.0416605", 15: "0.0101008", 20: "0.0024804", 25: "0.0006132",
          30: "0.0001522", 35: "0.0000379", 40: "0.0000095", 45: "0.0000024", 50: "0.0000006"},
}
NEEDED = {0.10: 5, 0.15: 8, 0.20: 11, 0.25: 15, 0.30: 24, 0.35: 41, 0.40: 89, 0.45: 340}  # P < 0.001
for q, rows in TABLE.items():
    for z, p in rows.items():
        assert f"{catch_up(q, z):.7f}" == p, (q, z, catch_up(q, z))
for q, z in NEEDED.items():
    assert next(n for n in range(1000) if catch_up(q, n) < 0.001) == z, (q, z)
for q in (0.1, 0.3):
    print(f"q {q * 100:.0f} " + " ".join(f"{z}:{catch_up(q, z):.7f}" for z in range(0, 6)))
print(f"need q30 {NEEDED[0.30]} q10 {NEEDED[0.10]}")
