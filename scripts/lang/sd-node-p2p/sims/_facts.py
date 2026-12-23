"""Constants the cards state, each with the file it was read from on 2026-12-22."""

# ethereum/consensus-specs specs/phase0/p2p-interface.md, "Gossipsub parameters"
MESH_D = 8
# ethereum/consensus-specs specs/deneb/p2p-interface.md, MAX_REQUEST_BLOCKS_DENEB
MAX_BLOCKS = 128
# bitcoin/bitcoin src/net.h MAX_OUTBOUND_FULL_RELAY_CONNECTIONS, src/net.cpp MAX_BLOCK_RELAY_ONLY_ANCHORS
BTC_OUTBOUND = 8
BTC_ANCHORS = 2
# Heilman et al., "Eclipse Attacks on Bitcoin's Peer-to-Peer Network", USENIX Security 2015, introduction
PAPER_YEAR = 2015
PAPER_BOTS = 4600
PAPER_PERCENT = 85
# ethereum/network-specs execution/snap.md, "Select a pivot P (typically HEAD-64)"
PIVOT_BEHIND = 64
# the walk is a toy: Alice dials eight, as many as Bitcoin Core's full outbound slots
TOY_DIALS = 8
