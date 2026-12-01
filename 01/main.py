import sys

from collections import defaultdict

counts = defaultdict(int)
with open(sys.argv[1]) as f:
    for line in map(str.strip, f):
        counts[int(line)] += 1

pairs = []
for k, v in counts.items():
    pairs.append((v, k))
pairs.sort(reverse=True)

print(pairs[0][1] * pairs[1][1] * pairs[2][1])

print(pairs[-1][1] * pairs[-2][1] * pairs[-3][1])
