"""One leaked normal child private key + the parent's public key and chain code = the parent private key."""
import hashlib
import hmac

import _hd

WORDS = _hd.mnemonic(bytes.fromhex("9e885d952ad362caeb4efe34a8e91bd2"))
m = _hd.master(_hd.seed(WORDS))


def climb(parent_public, child_key, number):
    """What Mallory computes: no private parent key is used."""
    data = _hd.ser_p(parent_public.K) + number.to_bytes(4, "big")
    t = int.from_bytes(hmac.new(parent_public.chain, data, hashlib.sha512).digest()[:32], "big")
    return t, (child_key - t) % _hd.N


# the parent is the external chain of account 0; the child is address number 2
chain = m.path("m/44'/60'/0'/0")
child = chain.child(2)
t, found = climb(chain.neuter(), child.k, 2)
assert found == chain.k
assert child.k == (chain.k + t) % _hd.N
# with the parent private key, every sibling follows
for i in range(4):
    assert _hd.Node(found, _hd.point(found), chain.chain, chain.depth).child(i).k == chain.child(i).k
print("normal child: parent private key recovered")
print("child key", format(child.k, "064x"))
print("public tweak", format(t, "064x"))
print("parent key", format(found, "064x"))

# the account's public key is just as dangerous: walk down to the chain, then climb twice from any address
account = m.path("m/44'/60'/0'")
pub = account.neuter()
assert pub.child(0).K == chain.K
_, chain_key = climb(pub.child(0), child.k, 2)
_, account_key = climb(pub, chain_key, 0)
assert account_key == account.k
print("account public key + one address key: account private key recovered")

# hardened child: the same subtraction gives a wrong key
hard = chain.child(_hd.HARD + 2)
_, wrong = climb(chain.neuter(), hard.k, _hd.HARD + 2)
assert wrong != chain.k and _hd.point(wrong) != chain.K
print("hardened child: the same subtraction fails")
# and above the hardened account level the climb stops
_, guess = climb(m.path("m/44'/60'").neuter(), account.k, _hd.HARD)
assert guess != m.path("m/44'/60'").k
print("account key does not give the level above")
