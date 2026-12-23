"""Back of the envelope numbers. All made up for the example, except Ethereum's 12 second slot."""
QUOTES_PER_S = 500
POOLS_PER_QUOTE = 100
SLOT_S = 12                    # ethereum.org, Blocks: slots are twelve seconds apart
POOLS_CHANGED_PER_BLOCK = 2400

per_quote_reads = QUOTES_PER_S * POOLS_PER_QUOTE
quotes_per_block = QUOTES_PER_S * SLOT_S
from_memory = POOLS_CHANGED_PER_BLOCK // SLOT_S
print("quotes a second", QUOTES_PER_S)
print("pools per quote", POOLS_PER_QUOTE)
print("node reads a second", per_quote_reads)
print("slot seconds", SLOT_S)
print("quotes between blocks", quotes_per_block)
print("pools changed per block", POOLS_CHANGED_PER_BLOCK)
print("updates a second from blocks", from_memory)
assert (per_quote_reads, quotes_per_block, from_memory) == (50_000, 6_000, 200)
