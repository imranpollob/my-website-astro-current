"""The attestation deadline, and what a slow block does to it."""
import _toy as t

DUE = t.due_ms(3333)          # ATTESTATION_DUE_BPS, mainnet today
NEXT = t.due_ms(2500)         # ATTESTATION_DUE_BPS_GLOAS, the scheduled upgrade
assert (DUE, NEXT) == (4000, 3000)

run = t.blocks()
times = [ms for ms, _ in run]
typical, slow = t.pct(times, 50), t.pct(times, 99)
fast_done, slow_done = t.ARRIVE_MS + typical, t.ARRIVE_MS + slow
# the story holds under today's deadline and under the next one
for due in (DUE, NEXT):
    assert fast_done < due < slow_done

missed = [(ms, hit) for ms, hit in run if t.ARRIVE_MS + ms > DUE]
share = len(missed) / len(run)
disk = sum(1 for _, hit in missed if "disk" in hit) / len(missed)
assert 0.014 < share < 0.017 and disk > 0.99       # past the deadline: the disk waits
assert 6.4 * 60 == 32 * t.SLOT_MS / 1000            # one vote an epoch

print(f"due_ms {DUE} next_due_ms {NEXT} arrive_ms {t.ARRIVE_MS}")
print(f"slot_ms {t.SLOT_MS}")
print(f"typical_ms {typical:.0f} typical_done_ms {fast_done:.0f}")
print(f"slow_ms {slow:.0f} slow_done_ms {slow_done:.0f}")
print(f"past_deadline_percent {100 * share:.1f} of_those_disk_percent {100 * disk:.0f}")
