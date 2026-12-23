"""Schnorr identification on the toy group: completeness, a guessing cheater, a reused commitment,
and transcripts that can be made without the secret."""
import random
from collections import Counter

from _zk import CHALLENGES, G, P, Q, check, example, fake, is_prime, public, recover, response

assert is_prime(P) and is_prime(Q) and P == 2 * Q + 1
assert pow(G, Q, P) == 1 and G != 1 and CHALLENGES == 16 <= Q
print(f"toy group p {P} q {Q} g {G} challenges {CHALLENGES}")

ex = example()
a, A, v, V, c, r = (ex[k] for k in ("a", "A", "v", "V", "c", "r"))
assert check(A, V, c, r)
print(f"secret {a} public {A}")
print(f"commit v {v} V {V}")
print(f"challenge {c}")
print(f"response {r}")
print(f"verify g^r {pow(G, r, P)} times A^c {pow(A, c, P)} equals {pow(G, r, P) * pow(A, c, P) % P}")

# completeness: every random number and every challenge passes
assert all(check(A, public(x), e, response(a, x, e)) for x in range(Q) for e in range(CHALLENGES))
print(f"honest runs checked: {Q * CHALLENGES}, all pass")

# soundness: a faker prepares for one guessed challenge, and passes exactly when that one is asked
for guess in range(CHALLENGES):
    Vf = fake(A, guess, 321)
    assert [check(A, Vf, e, 321) for e in range(CHALLENGES)] == [e == guess for e in range(CHALLENGES)]
rng = random.Random(7)
TRIALS = 100_000
wins = 0
for _ in range(TRIALS):
    guess, rf = rng.randrange(CHALLENGES), rng.randrange(Q)
    Vf = fake(A, guess, rf)
    wins += check(A, Vf, rng.randrange(CHALLENGES), rf)
assert abs(wins / TRIALS - 1 / CHALLENGES) < 0.003
print(f"faker passes {wins} of {TRIALS} = {wins / TRIALS:.4f}, one in {CHALLENGES} is {1 / CHALLENGES:.4f}")

# the card's faked run: guess a challenge, pick a response, fit the commitment
guess, rf = 9, 700
Vf = fake(A, guess, rf)
assert check(A, Vf, guess, rf)
asked = 4
assert not check(A, Vf, asked, rf)
print(f"faker guess {guess} response {rf} commitment {Vf} asked {asked} fails")

# a reused commitment with two challenges gives away the secret
c2, r2 = ex["c2"], ex["r2"]
assert c2 != c and check(A, V, c2, r2)
got = recover(c, r, c2, r2)
assert got == a
print(f"reuse V {V} c {c} r {r} c2 {c2} r2 {r2} recovered {got}")

# zero knowledge (honest verifier): faked transcripts are exactly as likely as real ones
real = Counter((public(x), e, response(a, x, e)) for x in range(Q) for e in range(CHALLENGES))
made = Counter((fake(A, e, s), e, s) for s in range(Q) for e in range(CHALLENGES))
assert real == made
print(f"real transcripts {sum(real.values())}, made without the secret {sum(made.values())}, same set: True")
