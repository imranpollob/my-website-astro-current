"""One forged message against a rate limit and a pause switch."""
from _facts import BUCKET, PAUSE_AFTER_HOURS, QUORUM, REFILL_PER_HOUR, VAULT
from _far import Far, attest, lock

keys = range(QUORUM)                                        # Mallory holds enough stolen keys

open_far = Far()
forged = lock(1, to="Mallory", amount=VAULT)
assert open_far.deliver(forged, attest(forged, keys)) == "minted"

far = Far(bucket=BUCKET)
assert far.deliver(forged, attest(forged, keys)) == "over the limit"      # larger than the bucket: refused whole
seq = 1
for step in range(0, 60 * 5):                               # Mallory asks again every minute, for five hours
    hour = step / 60
    if hour > PAUSE_AFTER_HOURS:
        far.paused = True
    far.left = min(far.cap, far.left + far.refill * (hour - far.at))
    far.at = hour
    piece = int(far.left + 1e-6)
    if piece:
        seq += 1
        m = lock(seq, to="Mallory", amount=piece)
        far.left += 1e-6
        far.deliver(m, attest(m, keys), hour)
lost = far.minted
assert lost <= BUCKET + REFILL_PER_HOUR * PAUSE_AFTER_HOURS
assert lost == BUCKET + REFILL_PER_HOUR * PAUSE_AFTER_HOURS       # "seven hundred"
assert far.paused

print(f"bucket {BUCKET} refill {REFILL_PER_HOUR} an hour, pause after {PAUSE_AFTER_HOURS} hours")
print(f"no limit: lost {open_far.minted}")
print(f"one forged {VAULT}: refused")
print(f"split into pieces: lost {lost}")
