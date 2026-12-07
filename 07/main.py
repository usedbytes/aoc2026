import sys

known_locations = {}

unknown_locations = {}

with open(sys.argv[1]) as f:
    for line in map(str.strip, f):
        location, rest = line.split(" is ")
        parts = rest.split()

        if parts[0] == "at":
            x, y = parts[1].split(",")
            known_locations[location] = (int(x), int(y))
        elif parts[0] == "between":
            op = "between"
            depends = (parts[1], parts[3])
            unknown_locations[location] = (depends, op)
        else:
            op = "delta"
            depends = (parts[2],)
            dx, dy = parts[0].split(",")
            delta = (int(dx), int(dy))
            unknown_locations[location] = (depends, op, delta)

explore = []

if "SHOVEL" in unknown_locations:
    explore.append("SHOVEL")

while len(explore) > 0:
    loc = explore[-1]
    details = unknown_locations[loc]
    deps = details[0]
    resolved = True
    for dep in deps:
        if dep in unknown_locations:
            resolved = False
            explore.append(dep)

    if resolved:
        explore = explore[:-1]
        unknown_locations.pop(loc)
        op = details[1]
        if op == "between":
            a = known_locations[deps[0]]
            b = known_locations[deps[1]]
            x = (a[0] + b[0]) // 2
            y = (a[1] + b[1]) // 2
        else:
            assert op == "delta"
            a = known_locations[deps[0]]
            x = a[0] + details[2][0]
            y = a[1] + details[2][1]
        known_locations[loc] = (x, y)

assert "SHOVEL" in known_locations

shovel = known_locations["SHOVEL"]
print(f"{shovel[0]},{shovel[1]}")
