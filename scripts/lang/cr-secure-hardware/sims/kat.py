"""Known-answer tests for the library calls the toy box uses, against published vectors."""
from Crypto.Cipher import AES
from Crypto.Hash import SHA256
from Crypto.Signature import eddsa

# RFC 8032, section 7.1, TEST 1 (empty message)
sk = eddsa.import_private_key(bytes.fromhex("9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60"))
assert sk.public_key().export_key(format="raw").hex() == "d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a"
sig = eddsa.new(sk, "rfc8032").sign(b"")
assert sig.hex() == ("e5564300c360ac729086e2cc806e828a84877f1eb8e5d974d873e06522490155"
                     "5fb8821590a33bacc61e39701cf9b46bd25bf5f0595bbe24655141438e7a100b")
print("Ed25519 RFC 8032 test 1: ok")

# SHA-256 of "abc", the FIPS 180 example
assert SHA256.new(b"abc").hexdigest() == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
print("SHA-256 abc: ok")

# AES-GCM, McGrew and Viega test case 1 (zero key, zero IV, empty text)
ct, tag = AES.new(bytes(16), AES.MODE_GCM, nonce=bytes(12)).encrypt_and_digest(b"")
assert ct == b"" and tag.hex() == "58e2fccefa7e3061367f1d57a4e7455a"
print("AES-GCM test case 1: ok")
