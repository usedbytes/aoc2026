import sys

from collections import defaultdict

wp_value = {
        "r": 0,
        "o": 1,
        "y": 2,
        "g": 3,
        "b": 4,
        "v": 5,
}

counts = defaultdict(int)

with open(sys.argv[1]) as f:
    program = f.read().strip()

    ans1 = 0
    wp1 = 0 # start at r
    for c in program:
        counts[c] += 1
        wp2 = wp_value[c]
        distance = wp2 - wp1
        if distance <= 0:
            distance += 6
        ans1 += distance
        wp1 = wp2
    print(ans1)

furthest = [
  "rvbgyo",
  "orvbgy",
  "yorvbg",
  "gyorvb",
  "bgyorv",
  "vbgyor",
]

# Start at red again
wp1 = 0
ans2 = 0

while True:
    wps = furthest[wp1]

    found = False
    for c in wps:
       if counts.get(c):
           counts[c] = counts[c] - 1
           wp2 = wp_value[c]
           found = True
           break

    if not found:
        assert all([v == 0 for v in counts.values()])
        break

    distance = wp2 - wp1
    if distance <= 0:
        distance += 6
    ans2 += distance
    wp1 = wp2
print(ans2)
