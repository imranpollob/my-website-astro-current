"""Bytes in a simple ether payment, as quoted from a source (not simulated).

Source: Vitalik Buterin, "An Incomplete Guide to Rollups", 5 January 2021,
https://vitalik.eth.limo/general/2021/01/05/rollup.html
"A simple Ethereum transaction (to send ETH) takes ~110 bytes. An ETH transfer
on a rollup, however, takes only ~12 bytes."
"""
LAYER_ONE, ROLLUP = 110, 12

print(f"year 2021 layer_one_bytes {LAYER_ONE} rollup_bytes {ROLLUP}")
assert ROLLUP < LAYER_ONE
