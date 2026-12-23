"""Flooding every peer against a mesh of a few peers, on a made-up network."""
import random

from _facts import MESH_D
from _net import mix, ring, spread

N, PEERS, BLOCK_KB, NOTES = 1000, 50, 100, 6     # made-up, except MESH_D
rng = random.Random(7)
order = list(range(N))
rng.shuffle(order)
mesh = ring(order, 1, MESH_D // 2)                          # the few that get whole blocks
extra = ring(order, MESH_D // 2 + 1, PEERS // 2)            # the other connections
mix(mesh, rng, extra)
mix(extra, rng, mesh)
assert not any(mesh[i] & extra[i] for i in range(N))
full = [mesh[i] | extra[i] for i in range(N)]
assert all(len(s) == PEERS for s in full)


def hops_to(heard, share=0.99):
    hops = sorted(heard.values())
    return hops[int(share * N) - 1]


for name, graph in (("flood", full), ("mesh", mesh)):
    heard, copies = spread(graph)
    assert len(heard) == N
    avg = sum(copies) / N
    sends = len(graph[1]) - 1
    print(f"{name} copies {avg:.1f} sends {sends} upload_kb {sends * BLOCK_KB} hops99 {hops_to(heard)}")
    for h in range(max(heard.values()) + 1):
        print(f"{name} hop {h} reached {sum(v <= h for v in heard.values())}")

flood_heard, flood_copies = spread(full)
mesh_heard, mesh_copies = spread(mesh)
assert round(sum(flood_copies) / N) == PEERS - 1 == 49
assert round(sum(mesh_copies) / N) == MESH_D - 1 == 7
assert (PEERS - 1) * BLOCK_KB == 4900 and (MESH_D - 1) * BLOCK_KB == 700
assert hops_to(flood_heard) < hops_to(mesh_heard)          # flooding wins on hops ...
assert sum(mesh_copies) * 6 < sum(flood_copies)            # ... the mesh wins on traffic

# A node whose mesh peers all stay silent hears nothing, until another peer's short note reaches it.
victim = 500
silent = set(mesh[victim])
heard, _ = spread(mesh, silent=silent)
assert victim not in heard
tellers = [p for p in rng.sample(sorted(full[victim] - mesh[victim]), NOTES) if p in heard]
assert tellers                                            # an honest peer holds the block, and says so
print(f"victim silent_mesh_peers {len(silent)} heard_without_notes {victim in heard} notes_from {len(tellers)}")
print(f"toy nodes {N} peers {PEERS} block_kb {BLOCK_KB}")
