"""A toy lock-and-mint bridge shared by the sims. Coins are whole ether, balances only."""


class Bridge:
    def __init__(self, once=True):
        self.vault = 0       # ether locked on the home chain
        self.wrapped = {}    # wrapped balances on the far chain
        self.home = {}       # ether released back on the home chain
        self.used = set()    # numbers of lock messages already minted
        self.once = once     # False: a careless contract that forgets used messages

    def supply(self):
        return sum(self.wrapped.values())

    def lock(self, amount):
        """Home side: the vault takes the coins."""
        self.vault += amount

    def mint(self, number, who, amount):
        """Far side: called only after the lock message has been believed."""
        if self.once and number in self.used:
            return False
        self.used.add(number)
        self.wrapped[who] = self.wrapped.get(who, 0) + amount
        return True

    def pay(self, a, b, amount):
        assert self.wrapped.get(a, 0) >= amount
        self.wrapped[a] -= amount
        self.wrapped[b] = self.wrapped.get(b, 0) + amount

    def burn(self, who, amount):
        """Burn on the far side, then release from the vault. False if the vault cannot pay."""
        if self.wrapped.get(who, 0) < amount or self.vault < amount:
            return False
        self.wrapped[who] -= amount
        self.vault -= amount
        self.home[who] = self.home.get(who, 0) + amount
        return True
