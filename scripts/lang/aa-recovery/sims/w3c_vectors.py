"""Check the two WebAuthn Level 3 test vectors the Foundry tests use, outside the contract code.

sims/webauthn-vectors.json is an excerpt of https://www.w3.org/TR/webauthn-3/ section 16 (16.2 and 16.4).
"""
import json
import os

from Crypto.Hash import SHA256
from Crypto.PublicKey import ECC
from Crypto.Signature import DSS
from Crypto.Util.asn1 import DerSequence

N = 0xFFFFFFFF00000000FFFFFFFFFFFFFFFFBCE6FAADA7179E84F3B9CAC2FC632551

data = json.load(open("webauthn-vectors.json"))["vectors"]
test = open(os.path.join("..", "test", "Passkey.t.sol")).read()

for name in ("uv_off", "uv_on"):
    v = data[name]
    key = ECC.construct(curve="P-256", d=int(v["private_key"], 16))
    assert int(key.pointQ.x) == int(v["qx"], 16) and int(key.pointQ.y) == int(v["qy"], 16)
    auth, cdj, der = (bytes.fromhex(v[k]) for k in ("authenticatorData", "clientDataJSON", "signature"))
    message = auth + SHA256.new(cdj).digest()
    DSS.new(key.public_key(), "fips-186-3", encoding="der").verify(SHA256.new(message), der)
    r, s = DerSequence().decode(der)
    client = json.loads(cdj)
    assert client["type"] == "webauthn.get"
    flags = auth[32]
    print(name, "section", v["section"])
    print(name, "signature_verifies 1")
    print(name, "s_in_upper_half", int(s > N // 2))
    print(name, "user_present", int(bool(flags & 0x01)))
    print(name, "user_verified", int(bool(flags & 0x04)))
    assert s > N // 2  # both published signatures need the flip the library asks for
    assert bool(flags & 0x04) == (name == "uv_on")
    # the Solidity test must carry these exact bytes
    for part in (v["qx"], v["qy"], v["challenge"], v["authenticatorData"], v["clientDataJSON"], "%064x" % r, "%064x" % s):
        assert part in test, (name, part[:24])
