"""EIP-55 on the key-one address: the pattern, then one mistyped character."""
from _ec import eip55, keccak256

RIGHT = "0x7E5F4552091A69125d5DfCb7b8C2659029395Bdf"
AT, NEW = 5, "b"  # the typo: character AT of the 40 (counted from 0) typed as NEW


def nibbles(address):
    return keccak256(address[2:].lower().encode()).hex()[:40]


def typo():
    body = RIGHT[2:]
    typed = "0x" + body[:AT] + NEW + body[AT + 1:]
    want = eip55(typed)
    wrong = [i for i in range(40) if i != AT and typed[2 + i] != want[2 + i]]
    return typed, want, wrong


if __name__ == "__main__":
    assert eip55(RIGHT.lower()) == RIGHT
    typed, want, wrong = typo()
    assert RIGHT[2 + AT].lower() != NEW and typed != want and len(wrong) >= 3
    # "a random typo slips through about one time in four thousand" (EIP-55: 0.0247%).
    assert 4000 < 1 / 0.000247 < 4100
    # An all lower-case address carries no checksum to test.
    assert RIGHT.lower() != RIGHT and not any(c.isupper() for c in RIGHT.lower()[2:])
    letters = sum(c.isalpha() for c in RIGHT[2:])
    print("address", RIGHT)
    print("nibbles", nibbles(RIGHT))
    print("letters", letters, "capitals", sum(c.isupper() for c in RIGHT[2:]))
    print("typed", typed)
    print("expected", want)
    print("letters now wrong", wrong)
