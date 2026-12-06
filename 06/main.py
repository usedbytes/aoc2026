import sys
import math

from collections import defaultdict
from dataclasses import dataclass, field

@dataclass
class Light:
    id: int
    others: set[int] = field(default_factory=set)

# Create lights by looking them up, so we don't need any kind of topo-sort
class LightDict(dict):
    def __missing__(self, id):
        light = Light(id)
        self[id] = light
        return light

lights = LightDict()

with open(sys.argv[1]) as f:
    for line in map(str.strip, f):
        a, bs = line.split("-")
        a = int(a)
        for b in bs.split(","):
            b = int(b)
            lights[a].others.add(b)
            lights[b].others.add(a)

# Corners have 2 connections, sides have 3
corners = set()
sides = set()
for light in lights.values():
    if len(light.others) == 2:
        corners.add(light.id)
    elif len(light.others) == 3:
        sides.add(light.id)

def print_grid(grid, size):
    for y in range(size):
        for x in range(size):
            id = grid[(x, y)]
            print(str(id).center(5), end="")
            if x < size - 1:
                print("----", end="")
        print("")
        if y < size - 1:
            print("  |      " * (size - 1), end="")
            print("  |  ")

grid = {}
left = None
above = None
size = int(math.sqrt(len(lights)))
y = 0
for y in range(size):
    x = 0
    for x in range(size):
        left = lights.get(grid.get((x - 1, y)))
        above = lights.get(grid.get((x, y - 1)))

        if x == 0 and y == 0:
            # Start from an arbitrary corner
            this_id = corners.pop()
        elif y == 0:
            # Top-edge
            this_id = next(filter(lambda l: l in sides or l in corners, left.others))
        elif x == 0:
            # Left edge
            assert len(above.others) == 1
            this_id = next(iter(above.others))
        else:
            # Everywhere else, there should only be one light connected above
            # and left
            new_ids = left.others.intersection(above.others)
            assert len(new_ids) == 1
            this_id = new_ids.pop()

        this_light = lights[this_id]

        if left is not None:
            left.others.remove(this_id)
            this_light.others.remove(left.id)
        if above is not None:
            above.others.remove(this_id)
            this_light.others.remove(above.id)

        grid[(x,y)] = this_id

mid = size // 2
print(grid[(mid, mid)])
