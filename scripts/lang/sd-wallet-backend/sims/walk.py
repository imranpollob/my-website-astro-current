"""The two walks on the cards: Bob pays Alice, then Mallory's payment is removed by a reorg."""
from _wallet import FINAL_DEPTH, Cache, Chain, Indexer, Notifier

chain = Chain()
ix, cache = Indexer(chain), Cache()
early, late = Notifier({"alice": "pending"}), Notifier({"alice": "final"})  # Alice chose "pending" on the cards


def screen():
    ix.sync(chain)
    for note in (early, late):
        note.check(ix, chain.finalized.number)
    at = ix.head.hash
    shown = cache.balance(chain, "alice", at)
    assert shown == ix.history_balance("alice")  # balance and history agree at one block
    final = cache.balance(chain, "alice", chain.finalized.hash)
    return shown, final


before = screen()
assert before == (10, 10)
print(f"start block {chain.head.number} balance {before[0]}")

chain.add([("t1", "bob", "alice", 5)])
shown, final = screen()
assert (shown, final) == (15, 10) and early.sent == [("t1", "pending", 5)] and late.sent == []
print(f"bob pays 5 in block {chain.head.number}: shown {shown} final {final} early alerts 1 final-choice alerts 0")

for _ in range(FINAL_DEPTH):
    assert late.sent == []
    chain.add([])
    shown, final = screen()
assert (shown, final) == (15, 15) and late.sent == [("t1", "final", 5)] and len(early.sent) == 1
print(f"final after {FINAL_DEPTH} blocks on top: shown {shown} final {final}")

# Mallory's payment is indexed, then the block that holds it is replaced
chain.add([("t2", "mallory", "alice", 9)])
shown, final = screen()
assert (shown, final) == (24, 15) and early.sent[-1] == ("t2", "pending", 9)
mal_block, old_hash = chain.head.number, chain.head.hash
print(f"mallory pays 9 in block {mal_block} hash {old_hash}: shown {shown} final {final}")

chain.reorg(1, [[], []], "swap")
added, removed = ix.sync(chain)
assert [t for t, _ in removed] == ["t2"] and not added
shown, final = screen()
assert shown == 15 and "t2" not in ix.rows
for _ in range(FINAL_DEPTH + 2):
    chain.add([])
    shown, final = screen()
assert (shown, final) == (15, 15)
got_early = sum(t == "t2" for t, _, _ in early.sent)
got_late = sum(t == "t2" for t, _, _ in late.sent)
assert (got_early, got_late) == (1, 0)
print(f"block {mal_block} replaced by {chain.blocks[mal_block - 100].hash}: shown {shown} "
      f"alerts for mallory early {got_early} final-choice {got_late}")
