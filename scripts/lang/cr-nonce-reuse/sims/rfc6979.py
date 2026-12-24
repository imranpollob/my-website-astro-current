"""Deterministic ECDSA (RFC 6979) on a real curve, with pycryptodome, against the RFC's appendix A.2.5.

P-256 with SHA-256, messages "sample" and "test". The library keeps the nonce to itself, so the RFC's
listed nonces are checked against it: nonce times the generator must give the signature's first half.
"""
from Crypto.Hash import SHA256
from Crypto.PublicKey import ECC
from Crypto.Signature import DSS

Q = 0xFFFFFFFF00000000FFFFFFFFFFFFFFFFBCE6FAADA7179E84F3B9CAC2FC632551
X = 0xC9AFA9D845BA75166B5C215767B1D6934E50C3DB36E89B127B8A622B120F6721
UX = 0x60FED4BA255A9D31C961EB74C6356D68C049B8923B61FA6CE669622E60F29FB6
UY = 0x7903FE1008B8BC99A41AE9E95628BC64F2F1B20C2D7E9F5177A3C294D4462299
VECTORS = {
    b"sample": (0xA6E3C57DD01ABE90086538398355DD4C3B17AA873382B0F24D6129493D8AAD60,
                0xEFD48B2AACB6A8FD1140DD9CD45E81D69D2C877B56AAF991C34D0EA84EAF3716,
                0xF7CB1C942D657C41D436C7A1B6E29F65F3E900DBB9AFF4064DC4AB2F843ACDA8),
    b"test": (0xD16B6AE827F17175E040871A1C7EC3500192C4C92677336EC2537ACAEE0008E0,
              0xF1ABB023518351CD71D881567B1EA663ED3EFCF6C5132B354F28D3B0B7D38367,
              0x019F4113742A2B14BD25926B49C649155F267E60D3814B4C0CC84250E46F0083),
}

key = ECC.construct(curve="P-256", d=X)
assert int(key.pointQ.x) == UX and int(key.pointQ.y) == UY
signer = DSS.new(key, "deterministic-rfc6979")

sigs = {}
for msg, (k, r, s) in VECTORS.items():
    sig = signer.sign(SHA256.new(msg))
    assert sig == signer.sign(SHA256.new(msg)), "same message must give the same signature"
    assert int.from_bytes(sig[:32], "big") == r and int.from_bytes(sig[32:], "big") == s
    DSS.new(key.public_key(), "fips-186-3").verify(SHA256.new(msg), sig)
    assert int((ECC.construct(curve="P-256", d=k).pointQ).x) % Q == r, "RFC nonce matches the first half"
    sigs[msg] = (r, s, k)

(r1, s1, k1), (r2, s2, k2) = sigs[b"sample"], sigs[b"test"]
assert k1 != k2 and r1 != r2
# The two-step solve has nothing to work with: forced through, it does not give the key.
z1, z2 = (int.from_bytes(SHA256.new(m).digest(), "big") for m in VECTORS)
guess_k = (z1 - z2) * pow(s1 - s2, -1, Q) % Q
guess_d = (s1 * guess_k - z1) * pow(r1, -1, Q) % Q
assert guess_d != X

for msg, (r, s, k) in sigs.items():
    print(msg.decode(), "nonce", f"{k:064X}"[:8], "first half", f"{r:064X}"[:8])
