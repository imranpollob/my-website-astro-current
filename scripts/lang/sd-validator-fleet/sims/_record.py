"""One signing record in front of the key. The rules are the slashable ones (is_slashable_attestation_data
and two different blocks in one slot, phase0) plus a low and a high watermark, as Web3Signer describes.
Stricter than EIP-3076 needs in one way: a vote is named by its target and head, not by a real signing root."""
from typing import NamedTuple


class Vote(NamedTuple):
    source: int
    target: int
    head: str


def slashable(a: Vote, b: Vote) -> bool:
    double = a != b and a.target == b.target
    surround = a.source < b.source and b.target < a.target
    return double or surround


class Record:
    """The signing record of one validator. sign_* returns True, or the reason for the refusal."""

    def __init__(self, votes=(), blocks=(), low=0, high=None):
        self.votes, self.blocks, self.low, self.high = list(votes), dict(blocks), low, high

    def outside(self, epoch):
        return epoch < self.low or (self.high is not None and epoch >= self.high)

    def sign_vote(self, v: Vote):
        if self.outside(v.target):
            return "outside the line"
        if v in self.votes:
            return True                                  # the same message again is harmless
        for old in self.votes:
            if slashable(old, v) or slashable(v, old):
                return "two votes, one epoch" if old.target == v.target else "surround"
        self.votes.append(v)
        return True

    def sign_block(self, slot: int, root: str):
        if self.blocks.get(slot, root) != root:
            return "two blocks, one slot"
        self.blocks[slot] = root
        return True
