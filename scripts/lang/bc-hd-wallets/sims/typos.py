"""How many wrong words does the 4-bit checksum of a 12-word sentence miss? Try every single-word swap."""
import _hd

words = _hd.mnemonic(bytes.fromhex("9e885d952ad362caeb4efe34a8e91bd2")).split()
passed = total = 0
for i in range(12):
    for other in _hd.WORDS:
        if other == words[i]:
            continue
        total += 1
        passed += _hd.valid(" ".join(words[:i] + [other] + words[i + 1 :]))
assert total == 12 * 2047
assert 1 / 18 < passed / total < 1 / 14  # about one in sixteen
print(f"single word swaps: {total}, still valid: {passed}, about 1 in {total / passed:.1f}")

# two examples for the card: the third word swapped for a neighbour on the list
at = 2
caught = slipped = None
for other in _hd.WORDS[_hd.WORDS.index(words[at]) + 1 :]:
    ok = _hd.valid(" ".join(words[:at] + [other] + words[at + 1 :]))
    if ok and slipped is None:
        slipped = other
    if not ok and caught is None:
        caught = other
print(f"word {at + 1} is {words[at]}: '{caught}' is rejected, '{slipped}' is accepted")
