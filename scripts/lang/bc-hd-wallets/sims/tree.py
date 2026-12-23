"""BIP-32 test vector 1 (strings copied from the BIP), and public derivation."""
import _hd

SEED = "000102030405060708090a0b0c0d0e0f"
VECTOR = [
    ("m",
     "xpub661MyMwAqRbcFtXgS5sYJABqqG9YLmC4Q1Rdap9gSE8NqtwybGhePY2gZ29ESFjqJoCu1Rupje8YtGqsefD265TMg7usUDFdp6W1EGMcet8",
     "xprv9s21ZrQH143K3QTDL4LXw2F7HEK3wJUD2nW2nRk4stbPy6cq3jPPqjiChkVvvNKmPGJxWUtg6LnF5kejMRNNU3TGtRBeJgk33yuGBxrMPHi"),
    ("m/0'",
     "xpub68Gmy5EdvgibQVfPdqkBBCHxA5htiqg55crXYuXoQRKfDBFA1WEjWgP6LHhwBZeNK1VTsfTFUHCdrfp1bgwQ9xv5ski8PX9rL2dZXvgGDnw",
     "xprv9uHRZZhk6KAJC1avXpDAp4MDc3sQKNxDiPvvkX8Br5ngLNv1TxvUxt4cV1rGL5hj6KCesnDYUhd7oWgT11eZG7XnxHrnYeSvkzY7d2bhkJ7"),
    ("m/0'/1",
     "xpub6ASuArnXKPbfEwhqN6e3mwBcDTgzisQN1wXN9BJcM47sSikHjJf3UFHKkNAWbWMiGj7Wf5uMash7SyYq527Hqck2AxYysAA7xmALppuCkwQ",
     "xprv9wTYmMFdV23N2TdNG573QoEsfRrWKQgWeibmLntzniatZvR9BmLnvSxqu53Kw1UmYPxLgboyZQaXwTCg8MSY3H2EU4pWcQDnRnrVA1xe8fs"),
]
m = _hd.master(bytes.fromhex(SEED))
for text, xpub, xprv in VECTOR:
    node = m.path(text)
    assert node.serialize() == xprv and node.neuter().serialize() == xpub
    print(f"vector 1 {text}: xprv and xpub match")

# normal child: private side and public side agree; hardened child: public side refuses
parent = m.path("m/0'")
for i in range(3):
    assert parent.child(i).K == parent.neuter().child(i).K
print("normal children 0, 1, 2: same public key from the private and the public parent")
try:
    parent.neuter().child(_hd.HARD)
    raise AssertionError("public derivation of a hardened child must fail")
except ValueError:
    print("hardened child from a public parent: refused")

# the same parent and number always give the same child
assert m.path("m/0'/1").k == _hd.master(bytes.fromhex(SEED)).path("m/0'/1").k
print("children per kind:", _hd.HARD)
