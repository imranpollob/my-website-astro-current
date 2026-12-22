"""An example private key (seeded, so public: never use it), its address, and the counts the cards state."""
import math
import random

from _ec import N, eth_address, keccak256, mul, pub_bytes


def alice_key():
    return random.Random(7).getrandbits(256)


def alice():
    k = alice_key()
    pub, doublings, additions = mul(k)
    return {"key": k, "bits": format(k, "0256b"), "pub": pub_bytes(pub).hex(),
            "hash": keccak256(pub_bytes(pub)).hex(), "address": eth_address(pub),
            "doublings": doublings, "additions": additions}


if __name__ == "__main__":
    a = alice()
    assert 0 < a["key"] < N
    assert len(a["bits"]) == 256 and len(bytes.fromhex(a["pub"])) == 64 and len(bytes.fromhex(a["hash"])) == 32
    assert len(a["address"]) == 42 and a["address"][2:].lower() == a["hash"][24:]
    # "a number with 78 digits", and almost every 256-bit number is a valid key.
    assert len(str(2**256)) == 78 and len(str(N)) == 78 and (2**256 - N) / 2**256 < 1e-38
    # "about two hundred fifty five doublings" for a 256-bit key.
    assert a["doublings"] == 255 and 100 < a["additions"] < 160
    # "about two to the 128 steps": Pollard rho takes about sqrt(pi n / 4) steps (SEC 1, B.1).
    rho = math.log2(math.sqrt(math.pi * N / 4))
    assert 127.5 < rho < 128
    print("key", format(a["key"], "064x"))
    print("public", a["pub"])
    print("keccak", a["hash"])
    print("address", a["address"])
    print("doublings", a["doublings"], "additions", a["additions"])
    print("pollard rho steps, log2", round(rho, 1))
