"""Run:  python test_recovery.py"""
import os
import random
import time
from itertools import combinations

import recovery as rc


def check(data, label):
    pieces = rc.encode(data)
    for lost in combinations(range(rc.N), 2):
        left = {i: p for i, p in enumerate(pieces) if i not in lost}
        assert rc.decode(left, len(data)) == data, (label, lost)
    print(f"PASS  {label}: all 15 ways of losing 2 pieces")


start = time.time()
check(os.urandom(100_000), "100,000 random bytes")
check(bytes([0]) * 9999, "all black")
check(bytes([255]) * 9999, "all white")
for n in (1, 2, 3, 5):
    check(os.urandom(n), f"{n} byte(s)")
photo = bytes(random.randrange(256) for _ in range(800 * 800 * 3))
check(photo, "800x800 colour photo size")

for four in combinations(range(rc.N), rc.K):
    assert rc.row_reduce([rc.generator()[i] for i in four])[1] == rc.K
print("PASS  all 15 sets of 4 rows have rank 4")

pieces = rc.encode(b"hello world!")
try:
    rc.decode({i: pieces[i] for i in range(3)}, 12)
    raise AssertionError("3 pieces should not be enough")
except ValueError:
    print("PASS  3 pieces are refused")
print(f"Finished in {time.time() - start:.1f} s")
