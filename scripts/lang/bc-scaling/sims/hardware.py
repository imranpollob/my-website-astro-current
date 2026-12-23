"""Hardware guidance for a validator, read from two fetched pages (December 2026). Figures read this file.

Ethereum, recommended for a validator: https://ethereum.org/developers/docs/nodes-and-clients/run-a-node/
  "64 GB recommended if validating", "50 MBit/s down / 15+ MBit/s up bandwidth (25+ MBit/s up if validating)"
Solana (Agave) validator: https://docs.anza.xyz/operations/requirements
  "256GB or more" of RAM; "For a staked node: at least 2 GBit/s symmetric connection is required"
"""
ETH = dict(ram_gb=64, down_mbit=50)
SOL = dict(ram_gb=256, down_mbit=2000)
assert SOL["ram_gb"] // ETH["ram_gb"] == 4 and SOL["down_mbit"] // ETH["down_mbit"] == 40
print(f"ethereum ram_gb {ETH['ram_gb']} down_mbit {ETH['down_mbit']}")
print(f"solana ram_gb {SOL['ram_gb']} down_mbit {SOL['down_mbit']}")
