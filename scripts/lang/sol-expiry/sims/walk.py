"""The walk on the card: every copy of the first transaction is lost, so it expires unseen."""
from _toy import Chain, withdrawal

chain = Chain(1000)
blockhash, last_valid = chain.latest()
a = withdrawal(blockhash)
print(f"signed A at block {chain.height}, last valid {last_valid}")
resends = 0
while chain.height <= last_valid:
    chain.new_block()
    if chain.height % 10 == 0 and chain.height <= last_valid:
        resends += 1  # lost on the way
print(f"resent the same bytes {resends} times, all lost")
assert chain.height == last_valid + 1
assert chain.status(a.signatures[0], search_history=True) is None
assert chain.check(a, chain.height + 1) == "BlockhashNotFound"
print(f"block {chain.height} is final: A is not there, and can never land")
blockhash, last_b = chain.latest()
b = withdrawal(blockhash)
assert b.signatures[0] != a.signatures[0]
chain.new_block()
assert chain.submit(b) == "ok"
print(f"signed B at block {last_b - 150}, last valid {last_b}, landed in block {chain.history[b.signatures[0]]}")
chain.new_block()
assert chain.submit(a) == "BlockhashNotFound" and len(chain.landed) == 1
print("a stray copy of A arrives: rejected. Alice got 5 SOL, once")
