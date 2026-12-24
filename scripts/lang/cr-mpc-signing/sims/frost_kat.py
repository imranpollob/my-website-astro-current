"""RFC 9591 appendix E.1, FROST(Ed25519, SHA-512): participants 1 and 3 of 3.

A check of the published test vector, using pycryptodome's point arithmetic and hashlib.
The vector's shares come from a trusted dealer, so this covers signing only.
"""
import hashlib
from Crypto.PublicKey import ECC
from Crypto.Signature import eddsa

L = 2**252 + 27742317777372353535851937790883648493
CTX = b"FROST-ED25519-SHA512-v1"
BASE = ECC._curves["ed25519"].G
H = lambda *p: hashlib.sha512(b"".join(p)).digest()
num = lambda b: int.from_bytes(b, "little")
ser = lambda s: s.to_bytes(32, "little")
hx = bytes.fromhex


def enc(point):
    return ECC.construct(curve="ed25519", point_x=point.x, point_y=point.y).export_key(format="raw")


secret = num(hx("7b1c33d3f5291d85de664833beb1ad469f7fb6025a0ec78b3a790c6e13a98304"))
pk = hx("15d21ccd7ee42959562fc8aa63224c8851fb3ec85a3faf66040d380fb9738673")
msg = hx("74657374")
share = {1: num(hx("929dcc590407aae7d388761cddb0c0db6f5627aea8e217f4a033f2ec83d93509")),
         2: num(hx("a91e66e012e4364ac9aaa405fcafd370402d9859f7b6685c07eed76bf409e80d")),
         3: num(hx("d3cb090a075eb154e82fdb4b3cb507f110040905468bb9c46da8bdea643a9a02"))}
rand = {1: (hx("0fd2e39e111cdc266f6c0f4d0fd45c947761f1f5d3cb583dfcb9bbaf8d4c9fec"),
            hx("69cd85f631d5f7f2721ed5e40519b1366f340a87c2f6856363dbdcda348a7501")),
        3: (hx("86d64a260059e495d0fb4fcc17ea3da7452391baa494d4b00321098ed2a0062f"),
            hx("13e6b25afb2eba51716a9a7d44130c0dbae0004a9ef8d7b5550c8a0e07c61775"))}
sig_share = {1: "001719ab5a53ee1a12095cd088fd149702c0720ce5fd2f29dbecf24b7281b603",
             3: "bd86125de990acc5e1f13781d8e32c03a9bbd4c53539bbc106058bfd14326007"}
sig = hx("36282629c383bb820a88b71cae937d41f2f2adfcc3d02e55507e2fb9e2dd3cbe"
         "bd9d2b0844e49ae0f3fa935161e1419aab7b47d21a37ebeae1f17d4987b3160b")

assert enc(BASE * secret) == pk
lam = {1: 3 * pow(3 - 1, -1, L) % L, 3: 1 * pow(1 - 3, -1, L) % L}
assert sum(lam[i] * share[i] for i in (1, 3)) % L == secret      # two shares carry the key
ids = (1, 3)                                                     # round one: two nonces each
nonce = {i: tuple(num(H(CTX, b"nonce", r, ser(share[i]))) % L for r in rand[i]) for i in ids}
comm = {i: (enc(BASE * nonce[i][0]), enc(BASE * nonce[i][1])) for i in ids}
listing = b"".join(ser(i) + comm[i][0] + comm[i][1] for i in ids)
prefix = pk + H(CTX, b"msg", msg) + H(CTX, b"com", listing)
rho = {i: num(H(CTX, b"rho", prefix, ser(i))) % L for i in ids}  # binding factors
R = None
for i in ids:
    term = BASE * ((nonce[i][0] + nonce[i][1] * rho[i]) % L)
    R = term if R is None else R + term
c = num(H(enc(R), pk, msg)) % L
z = {i: (nonce[i][0] + nonce[i][1] * rho[i] + lam[i] * share[i] * c) % L for i in ids}  # round two
for i in ids:
    assert ser(z[i]).hex() == sig_share[i]
assert enc(R) + ser((z[1] + z[3]) % L) == sig                    # the partials simply add
eddsa.new(eddsa.import_public_key(pk), "rfc8032").verify(msg, sig)   # the library's ordinary Ed25519 check
for i in ids:
    try:
        eddsa.new(eddsa.import_public_key(pk), "rfc8032").verify(msg, enc(R) + ser(z[i]))
        raise SystemExit("one partial must not verify")
    except ValueError:
        pass
print("RFC 9591 E.1: partials", sig_share[1][:8], "+", sig_share[3][:8], "->", sig.hex()[:8], sig.hex()[64:72])
print("passes the ordinary Ed25519 check, one partial alone does not; public key", pk.hex()[:8])
