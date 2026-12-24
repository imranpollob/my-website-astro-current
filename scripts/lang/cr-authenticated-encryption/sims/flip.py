"""Encryption alone: a flipped ciphertext bit flips the same plaintext bit, with no error."""
from _backup import NONCE, POS, RECORD, bits, keystream, mallory_edit, stream_decrypt, stream_encrypt

cipher = stream_encrypt(RECORD)
stream = keystream(len(RECORD))
assert cipher == bytes(p ^ s for p, s in zip(RECORD, stream))
assert stream_decrypt(cipher) == RECORD

edited = mallory_edit(cipher)
opened = stream_decrypt(edited)
# only the wallet number changed, the share came through untouched, nothing raised
assert opened[:POS] == RECORD[:POS] and opened[POS + 1:] == RECORD[POS + 1:]
assert chr(RECORD[POS]) == "2" and chr(opened[POS]) == "3"
assert bin(RECORD[POS] ^ opened[POS]).count("1") == 1 and RECORD[POS] ^ opened[POS] == cipher[POS] ^ edited[POS]
print("message  2", bits(RECORD[POS]))
print("stream    ", bits(stream[POS]))
print("locked    ", bits(cipher[POS]))
print("edited    ", bits(edited[POS]))
print("opened   " + chr(opened[POS]), bits(opened[POS]))
print("bits changed", bin(cipher[POS] ^ edited[POS]).count("1"))

# every single bit flip passes straight through
for i in range(len(cipher) * 8):
    mask = bytearray(len(cipher))
    mask[i // 8] = 1 << (i % 8)
    out = stream_decrypt(bytes(c ^ m for c, m in zip(cipher, mask)))
    assert bytes(a ^ b for a, b in zip(out, RECORD)) == bytes(mask)
print("all", len(cipher) * 8, "single bit flips pass through to the same plaintext bit")
