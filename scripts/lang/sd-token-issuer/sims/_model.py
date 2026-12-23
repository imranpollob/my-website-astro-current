"""A toy token issuer: a bank account, a ledger of wires, a mint key with an allowance, and three chains.

Money is in whole dollars, one token per dollar. Nothing here is a real issuer's code. The roles
(a minter with an allowance, a blacklist) follow the shape of Circle's FiatToken design document.

The accounting idea checked after every step: money that is confirmed in the bank (the reserve) equals
  tokens on all chains + money received but not yet minted + tokens burned but not yet paid
  + tokens burned on one chain and not yet minted on the next.
So the tokens in existence can never exceed the reserve.
"""


class Refused(Exception):
    pass


class Issuer:
    def __init__(self, allowance=1_000_000_000, chains=3):
        self.bank = 0                 # confirmed money, the reserve
        self.wires = {}               # bank reference -> [customer, amount, state]
        self.chains = [dict() for _ in range(chains)]
        self.allowance = allowance    # what the mint key may still mint
        self.approved = set()         # customers who passed identity and sanctions checks
        self.allow = {}               # address -> customer
        self.frozen = set()
        self.to_wire = []             # [customer, amount] burned, dollars not yet out
        self.transit = {}             # message id -> (dst, address, amount, final)
        self.used = set()             # message ids already minted
        self.next_msg = 0

    # ---- books ----
    def supply(self):
        return sum(sum(c.values()) for c in self.chains)

    def unminted(self):
        return sum(a for _, a, s in self.wires.values() if s == "confirmed")

    def unpaid(self):
        return sum(a for _, a in self.to_wire)

    def in_transit(self):
        return sum(m[2] for m in self.transit.values())

    def check(self):
        assert self.bank == self.supply() + self.unminted() + self.unpaid() + self.in_transit()
        assert self.supply() <= self.bank

    # ---- customers ----
    def approve(self, customer):
        self.approved.add(customer)

    def add_address(self, customer, address):
        if customer not in self.approved:
            raise Refused("not checked")
        self.allow[address] = customer

    # ---- money in ----
    def notice(self, ref, customer, amount, landed):
        """A message from the bank. The same reference is one wire, however often it arrives."""
        if ref not in self.wires:
            self.wires[ref] = [customer, amount, "pending"]
        w = self.wires[ref]
        if landed and w[2] == "pending":
            w[2] = "confirmed"
            self.bank += amount

    def mint(self, ref, address, chain):
        w = self.wires.get(ref)
        if w is None or w[2] != "confirmed":
            raise Refused("no confirmed money for this wire")
        customer, amount, _ = w
        if self.allow.get(address) != customer:
            raise Refused("address not on this customer's list")
        if address in self.frozen:
            raise Refused("address frozen")
        if amount > self.allowance:
            raise Refused("over the mint allowance")
        self.allowance -= amount
        self.chains[chain][address] = self.chains[chain].get(address, 0) + amount
        w[2] = "minted"

    # ---- tokens moving ----
    def transfer(self, chain, src, dst, amount):
        if src in self.frozen or dst in self.frozen:
            raise Refused("address frozen")
        book = self.chains[chain]
        if book.get(src, 0) < amount:
            raise Refused("not enough tokens")
        book[src] -= amount
        book[dst] = book.get(dst, 0) + amount

    # ---- money out ----
    def burn(self, chain, customer, amount):
        """Tokens the customer sent back to the issuer's redemption address are destroyed."""
        if customer not in self.approved:
            raise Refused("not checked")
        if self.chains[chain].get("redeem", 0) < amount:
            raise Refused("tokens have not arrived")
        self.chains[chain]["redeem"] -= amount
        self.to_wire.append([customer, amount])

    def wire_out(self, bounce=False):
        customer, amount = self.to_wire[0]
        if bounce:                    # the receiving bank returns it: the debt stays in the books
            return 0
        self.to_wire.pop(0)
        self.bank -= amount
        return amount

    # ---- across chains: burn on one, mint on the other ----
    def burn_for(self, src, address, amount, dst, dst_address):
        if address in self.frozen:
            raise Refused("address frozen")
        if self.chains[src].get(address, 0) < amount:
            raise Refused("not enough tokens")
        self.chains[src][address] -= amount
        mid = self.next_msg
        self.next_msg += 1
        self.transit[mid] = (dst, dst_address, amount, False)
        return mid

    def final(self, mid):
        d, a, n, _ = self.transit[mid]
        self.transit[mid] = (d, a, n, True)

    def mint_from(self, mid):
        if mid in self.used:
            raise Refused("message already used")
        d, a, n, is_final = self.transit[mid]
        if not is_final:
            raise Refused("burn not final")
        if a in self.frozen:
            raise Refused("address frozen")
        del self.transit[mid]
        self.used.add(mid)
        self.chains[d][a] = self.chains[d].get(a, 0) + n


def refused(f, *a):
    try:
        f(*a)
    except Refused as e:
        return str(e)
    raise AssertionError(f"not refused: {f.__name__}{a}")


def walk():
    """Alice's story for the walk card. Returns the state after each stage."""
    s = Issuer()
    stages = []

    def snap(name):
        s.check()
        stages.append((name, s.chains[0].get("alice", 0), s.chains[1].get("alice2", 0), s.supply(), s.bank))

    refused(s.add_address, "alice", "alice")
    s.approve("alice")
    s.add_address("alice", "alice")
    s.add_address("alice", "alice2")
    snap("checked")
    s.notice("w1", "alice", 100_000, False)
    refused(s.mint, "w1", "alice", 0)
    s.notice("w1", "alice", 100_000, True)
    snap("wire")
    s.mint("w1", "alice", 0)
    snap("mint")
    mid = s.burn_for(0, "alice", 40_000, 1, "alice2")
    s.check()
    refused(s.mint_from, mid)
    s.final(mid)
    s.mint_from(mid)
    refused(s.mint_from, mid)
    snap("moved")
    s.transfer(0, "alice", "redeem", 30_000)
    s.burn(0, "alice", 30_000)
    snap("burned")
    s.wire_out()
    snap("paid")
    return stages
