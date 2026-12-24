"""Toy chain used by exposure.py and figures.py: which public keys has an attacker seen?

Shor's algorithm needs the public key (BIP-360); a hash of it is not enough.
Output kinds follow BIP-360's table of exposed types."""

KEY_IN_OUTPUT = {"p2pk": True, "p2tr": True, "p2pkh": False}


class Chain:
    def __init__(self):
        self.outputs, self.published, self.mempool = [], set(), []

    def pay(self, owner, kind, amount):
        self.outputs.append([owner, kind, amount])
        if KEY_IN_OUTPUT[kind]:
            self.published.add(owner)

    def broadcast(self, owner, amount, change_to):
        """A spend shows the public key as soon as it is sent, before any block holds it."""
        self.mempool.append((owner, amount, change_to))
        self.published.add(owner)

    def confirm(self):
        for owner, amount, change_to in self.mempool:
            (i,) = [i for i, o in enumerate(self.outputs) if o[0] == owner and o[2] >= amount][:1]
            o = self.outputs.pop(i)
            if o[2] > amount:
                self.pay(change_to, "p2pkh", o[2] - amount)
        self.mempool = []

    def exposed(self):
        """Coins an attacker with Shor's algorithm has a public key for."""
        return sum(o[2] for o in self.outputs if o[0] in self.published)
