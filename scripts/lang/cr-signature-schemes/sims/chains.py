"""One withdrawal down three paths: what each signature looks like, and how Ethereum finds the sender."""
import _wallet as W

schnorr = W.schnorr_sign(bytes(32))
vrs = W.eth_sign()
eth = W.eth_bytes(vrs)
ed = W.ed_sign()
assert len(schnorr) == 64 and len(eth) == 65 and len(ed) == 64
assert W.schnorr_ok(schnorr) and W.ed_ok(ed)
# py_ecc made the Ethereum-style signature; pycryptodome, an independent library, accepts it.
from Crypto.Signature import DSS


class Hashed:  # hands the Keccak digest to DSS as an already computed hash
    digest_size, oid = 32, "2.16.840.1.101.3.4.2.1"

    def digest(self):
        return W.keccak256(W.MESSAGE)


DSS.new(W.secp_key().public_key(), "sec1").verify(Hashed(), eth[:64])

# Recovery: message hash plus signature gives back the signer's address. No public key is sent.
sender = W.eth_recover(vrs)
assert sender == W.eth_address()
# Change the message and recovery still returns an address, only a stranger's.
stranger = W.eth_recover(vrs, b"withdraw 9 coin to Bob")
assert stranger and stranger != sender
# The curves differ: a secp256k1 signature is not an Ed25519 signature.
assert not W.ed_ok(schnorr) and not W.ed_ok(eth[:64])

print("bitcoin  schnorr", len(schnorr), "bytes")
print("ethereum r,s,v  ", len(eth), "bytes, v", vrs[0])
print("solana   ed25519", len(ed), "bytes")
print("recovered", sender)
print("changed message recovers", stranger)
