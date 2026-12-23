"""A toy LSM read: six files, file 6 the newest, each with a filter of ten bits per key."""
import random

from _bloom import Bloom, best_k

FILES, KEYS, BPK = 6, 1000, 10
ACCOUNTS = 100_000


def build(seed):
    """Returns the files newest first: file 6 down to file 1. Only file 1, the oldest, holds Alice."""
    rng = random.Random(seed)
    files = []
    for n in range(FILES):
        keys = {f"acct-{i}" for i in rng.sample(range(ACCOUNTS), KEYS)}
        if n == FILES - 1:
            keys.add("Alice")
        f = Bloom(BPK * KEYS, best_k(BPK))
        for k in sorted(keys):
            f.add(k)
        files.append((keys, f))
    return files


def read(files, key, filters=True):
    """Newest first. Returns (files read, file that holds the key or None, filter answers)."""
    reads, answers = 0, []
    for i, (keys, f) in enumerate(files):
        n = FILES - i
        if filters and not f.maybe(key):
            answers.append("no")
            continue
        answers.append("maybe")
        reads += 1
        if key in keys:
            return reads, n, answers
    return reads, None, answers


# the story: the first seed where exactly file 3 gives Alice a false maybe
seed = 0
while read(build(seed), "Alice")[2] != ["no", "no", "no", "maybe", "no", "maybe"]:
    seed += 1
files = build(seed)
reads, found, answers = read(files, "Alice")
assert found == 1 and reads == 2 and "Alice" not in files[FILES - 3][0]
assert read(files, "Alice", filters=False)[0] == 6
print("story seed", seed, "answers_file6_to_file1", " ".join(answers), "files_read", reads, "of", FILES)

# ten thousand keys that no file holds
rng = random.Random(7)
present = set().union(*(k for k, _ in files))
missing = []
while len(missing) < 10_000:
    k = f"acct-{rng.randrange(ACCOUNTS, 10 * ACCOUNTS)}"
    assert k not in present
    missing.append(k)
without = sum(read(files, k, filters=False)[0] for k in missing)
with_ = sum(read(files, k)[0] for k in missing)
assert without == 60_000 and 300 < with_ < 700
print("missing lookups 10000 reads_without", without, "reads_with", with_)

# a key that is there is always found, filter or not
for k in rng.sample(sorted(present), 2000):
    assert read(files, k)[1] == read(files, k, filters=False)[1] is not None
print("present keys always found: yes")
