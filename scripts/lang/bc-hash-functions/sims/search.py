"""A toy 16-bit fingerprint: matching one given message against finding any twins."""
from _hashing import *

other, tries = toy_match(MSG_A, "Alice pays Mallory {} coins")
assert other != MSG_A and toy(other) == toy(MSG_A)
a, b, n = toy_twins("note {}")
assert a != b and toy(a) == toy(b)
match, twins = toy_averages()
assert abs(match / EXPECTED_MATCH - 1) < 0.3 and abs(twins / EXPECTED_TWINS - 1) < 0.2
assert EXPECTED_MATCH == 65536 and 300 < EXPECTED_TWINS < 340
assert tries > 20 * n
assert 63_500 < match < 64_500 and 325 < twins < 335  # "sixty four thousand", "three hundred thirty"
assert 0.5 < shared_birthday(23) < 0.51 and shared_birthday(22) < 0.5
print(f"given {MSG_A!r} -> {toy(MSG_A)}")
print(f"match: {other!r} after {tries} tries")
print(f"twins: {a!r} and {b!r} -> {toy(a)} after {n} tries")
print(f"average tries over 100 runs: match {match:.0f}, twins {twins:.0f}")
print(f"expected: match {EXPECTED_MATCH}, twins {EXPECTED_TWINS:.0f}")
print(f"23 people, some shared birthday: {shared_birthday(23):.3f}")
assert 23 * 22 // 2 == 253
print("pairs among 23 people:", 23 * 22 // 2)
