import sys

from itertools import combinations

def find_trees(line):
    result = []
    for i, c in enumerate(line):
        if c == '#':
            result.append(i)
    return result

all_trees = set()
with open(sys.argv[1]) as f:
    for y, line in enumerate(map(str.strip, f)):
        trees = find_trees(line)
        all_trees.update(
            (x, y) for x in trees
        )

seen = set()
ans1 = 0
ans2 = 0

# Brute force combinations? It's ~1,000,000 pairs
for c1, c2 in combinations(all_trees, 2):
    dx = c2[0] - c1[0]
    dy = c2[1] - c1[1]

    c3 = (c1[0] - dy, c1[1] + dx)
    c4 = (c2[0] - dy, c2[1] + dx)

    corners = tuple(sorted((c1, c2, c3, c4)))

    if c3 in all_trees and c4 in all_trees:
        if corners not in seen:
            seen.add(corners)
            if dx == 0 or dy == 0:
                ans1 += 1
            ans2 += 1

print(ans1)
print(ans2)
