import sys

from itertools import combinations

def find_trees(line):
    result = []
    for i, c in enumerate(line):
        if c == '#':
            result.append(i)
    return result

bottoms = None
ans1 = 0
with open(sys.argv[1]) as f:
    for i, line in enumerate(map(str.strip, f)):
        if bottoms is None:
            bottoms = [[] for j in range(len(line))]

        trees = find_trees(line)

        # "pair" is a possible top, queue up a check for bottom
        for pair in combinations(trees, 2):
            space = pair[1] - pair[0]
            bottom_row = i + space
            if bottom_row < len(bottoms):
                bottoms[bottom_row].append(pair)

        # check any bottoms
        for pair in bottoms[i]:
            if pair[0] in trees and pair[1] in trees:
                ans1 += 1
print(ans1)
