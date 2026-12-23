"""The card example: twelve words to Ethereum addresses on BIP-44 paths (coin type 60 from SLIP-44)."""
import hashlib
import hmac

import _hd

WORDS = _hd.mnemonic(bytes.fromhex("9e885d952ad362caeb4efe34a8e91bd2"))


def address(path, passphrase=""):
    return _hd.eth_address(_hd.master(_hd.seed(WORDS, passphrase)).path(path).K)


s = _hd.seed(WORDS)
m = _hd.master(s)
raw = hmac.new(b"Bitcoin seed", s, hashlib.sha512).digest()
assert m.k == int.from_bytes(raw[:32], "big") and m.chain == raw[32:]
print("words", WORDS)
print("seed", s.hex())
print("master key", format(m.k, "064x"))
print("chain code", m.chain.hex())
rows = {}
for path in ("m/44'/60'/0'/0/0", "m/44'/60'/0'/0/1", "m/44'/60'/0'/0/2", "m/44'/60'/0'/0/3",
             "m/44'/60'/1'/0/0", "m/44'/60'/0'/1/0",
             "m/0'/0/0"):  # the last is BIP-32's default layout
    rows[path] = address(path)
    print(path, rows[path])
assert len(set(rows.values())) == len(rows)
# rebuilt from scratch: the same addresses (nothing random after the words)
assert address("m/44'/60'/0'/0/0") == rows["m/44'/60'/0'/0/0"]
# every passphrase gives a valid seed and a different wallet
for phrase in ("river", "River"):
    a = address("m/44'/60'/0'/0/0", phrase)
    assert len(_hd.seed(WORDS, phrase)) == 64 and a != rows["m/44'/60'/0'/0/0"]
    print(f"passphrase {phrase!r}: seed starts {_hd.seed(WORDS, phrase).hex()[:8]}, address {a}")
