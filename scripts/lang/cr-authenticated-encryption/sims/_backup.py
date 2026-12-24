"""The toy backup used by the sims and by figures.py. The key, nonces and share are toy values
from a seeded generator. The ciphers are pycryptodome's, checked against published vectors in kat.py.
A real system draws a fresh key from a secure random source and never reuses a nonce."""
import random

from Crypto.Cipher import AES

_r = random.Random(7)
KEY = _r.randbytes(32)        # the exchange's backup key
NONCE = _r.randbytes(12)      # nonce of the record used on the cards
NONCE2 = _r.randbytes(12)     # a second, different nonce
NONCE3 = _r.randbytes(12)
SHARE2 = _r.randbytes(16)     # toy key share of wallet 2
SHARE3 = _r.randbytes(16)     # toy key share of wallet 3
SHARE2_NEW = _r.randbytes(16) # wallet 2's share after a later change

PREFIX = b"wallet="
RECORD = PREFIX + b"2;share=" + SHARE2
POS = len(PREFIX)             # the byte that holds the wallet number


def stream_encrypt(plain, nonce=NONCE):
    return AES.new(KEY, AES.MODE_CTR, nonce=nonce).encrypt(plain)


stream_decrypt = stream_encrypt  # XOR with the same stream undoes itself


def keystream(n, nonce=NONCE):
    return stream_encrypt(bytes(n), nonce)


def flip(data, pos, mask):
    return data[:pos] + bytes([data[pos] ^ mask]) + data[pos + 1:]


def mallory_edit(cipher):
    """Mallory knows the layout and guesses the number is 2. No key needed."""
    return flip(cipher, POS, ord("2") ^ ord("3"))


def seal(plain, nonce, aad=b""):
    c = AES.new(KEY, AES.MODE_GCM, nonce=nonce, mac_len=16)
    c.update(aad)
    return c.encrypt_and_digest(plain)


def open_(cipher, tag, nonce, aad=b""):
    """Plaintext, or None when the tag check fails."""
    c = AES.new(KEY, AES.MODE_GCM, nonce=nonce, mac_len=16)
    c.update(aad)
    try:
        return c.decrypt_and_verify(cipher, tag)
    except ValueError:
        return None


# A backup file in the final design: the wallet id stays readable, the share is locked.
def backup(wallet, share, nonce, version=None):
    aad = wallet_aad(wallet, version)
    cipher, tag = seal(share, nonce, aad)
    return {"wallet": wallet, "version": version, "nonce": nonce, "cipher": cipher, "tag": tag}


def wallet_aad(wallet, version=None):
    s = f"wallet={wallet}" if version is None else f"wallet={wallet};version={version}"
    return s.encode()


def restore(file, wanted_wallet, wanted_version=None):
    """Right way: the id (and version) come from whoever asks, never from the file."""
    return open_(file["cipher"], file["tag"], file["nonce"], wallet_aad(wanted_wallet, wanted_version))


def bits(b):
    return format(b, "08b")
