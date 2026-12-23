"""The same lock message delivered twice: a careless contract mints twice, a careful one refuses."""
from _bridge import Bridge

for name, once in (("careless", False), ("careful", True)):
    b = Bridge(once=once)
    b.lock(5)
    first = b.mint(1, "Alice", 5)
    second = b.mint(1, "Alice", 5)
    print(f"{name} first {'minted' if first else 'refused'} second {'minted' if second else 'refused'} vault {b.vault} supply {b.supply()}")
    assert first and (second is (not once))
    assert (b.supply() == b.vault) is once
