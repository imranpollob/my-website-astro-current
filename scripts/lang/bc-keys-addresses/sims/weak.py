"""How small a search a 32-bit seed leaves, next to a full 256-bit key (1inch's Profanity report)."""
seeds = 2**32
assert seeds == 4_294_967_296 and 4e9 < seeds < 5e9  # "about four billion"
assert len(str(2**256)) - len(str(seeds)) == 68
print("32-bit seeds", f"{seeds:,}")
print("256-bit keys has", len(str(2**256)), "digits")
