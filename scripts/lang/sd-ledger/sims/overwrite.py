"""Store money as one number: two deposits land at once and one of them vanishes. Toy data."""
row = {"alice": 100}
read_a = row["alice"]              # request A: 20 coins from Bob
read_b = row["alice"]              # request B: 50 coins of pay
row["alice"] = read_a + 20
after_a = row["alice"]
row["alice"] = read_b + 50
after_b = row["alice"]
expected = 100 + 20 + 50
assert (read_a, read_b, after_a, after_b, expected) == (100, 100, 120, 150, 170)
print(f"start {read_a} deposits 20 50")
print(f"writes {after_a} then {after_b}")
print(f"expected {expected} lost {expected - after_b}")
assert list(row) == ["alice"]                   # one number per account, nothing else was kept
