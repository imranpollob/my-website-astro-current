"""A node hashes the accounts it loaded and compares with the hash the network agreed on."""
import hashlib

assert hashlib.sha256(b"abc").hexdigest() == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"  # FIPS 180-2


def digest(accounts):
    text = ";".join(f"{a}={v}" for a, v in sorted(accounts.items()))
    return hashlib.sha256(text.encode()).hexdigest()[:6]


honest = {"Alice": 6, "Bob": 4, "Mallory": 0, "Shop": 0}
lie = dict(honest, Mallory=1000)
assert digest(lie) != digest(honest)
for name, value in honest.items():
    print("row", name, value)
print("agreed", digest(honest))
print("loaded", digest(lie))
print("mallory", lie["Mallory"])
