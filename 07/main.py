import sys

from collections import defaultdict

known_locations = {}

relationships = defaultdict(set)

with open(sys.argv[1]) as f:
    for line in map(str.strip, f):
        location, rest = line.split(" is ")
        parts = rest.split()

        if parts[0] == "at":
            x, y = parts[1].split(",")
            coord = (int(x), int(y))
            known_locations[location] = coord
        elif parts[0] == "between":
            locations = (parts[1], location, parts[3])
            for loc in locations:
                relationships[loc].add(("between", locations))
        else:
            op = "delta"
            start = parts[2]
            dx, dy = map(int, parts[0].split(","))

            # When "start" is known, "location" is at start + (dx, dy)
            # When "location" is known, "start" is at location - (dx, dy)
            relationships[start].add(("delta", (location,), (dx, dy)))
            relationships[location].add(("delta", (start,), (-dx, -dy)))

def evaluate_relationships(location):
    rels = relationships[location]
    resolved = []
    for r in rels:
        if r[0] == "delta":
            end = r[1][0]
            if end in known_locations:
                continue

            start = known_locations.get(location)
            if start is None:
                continue

            x = start[0] + r[2][0]
            y = start[1] + r[2][1]
            known_locations[end] = (x, y)
            resolved.append(end)
        elif r[0] == "between":
            ## Can be resolved once any two of its points are known
            a, b, c = r[1]
            known_a, known_b, known_c = [x in known_locations for x in r[1]]
            known_a, known_b, known_c = [x in known_locations for x in (a, b, c)]
            if known_a and known_c and not known_b:
                # Calculate b
                a = known_locations[a]
                c = known_locations[c]
                x = (a[0] + c[0]) // 2
                y = (a[1] + c[1]) // 2
                known_locations[b] = (x, y)
                resolved.append(b)
            elif known_b and known_c and not known_a:
                # Calculate a
                b = known_locations[b]
                c = known_locations[c]
                x = b[0] - (c[0] - b[0])
                y = b[1] - (c[1] - b[1])
                known_locations[a] = (x, y)
                resolved.append(a)
            elif known_a and known_b and not known_c:
                # Calculate c
                a = known_locations[a]
                b = known_locations[b]
                x = b[0] + (b[0] - a[0])
                y = b[1] + (b[1] - a[1])
                known_locations[c] = (x, y)
                resolved.append(c)
    return resolved

to_check = list(known_locations.keys())
while "SHOVEL" not in known_locations:
    new_to_check = []
    for l in to_check:
        resolved = evaluate_relationships(l)
        print(f"{l} resolved {resolved}")
        new_to_check.extend(resolved)
    print(f"Next iter: {new_to_check}")
    if new_to_check == []:
        new_to_check = known_locations.keys()
    to_check = new_to_check

assert "SHOVEL" in known_locations
shovel = known_locations["SHOVEL"]
print(f"{shovel[0]},{shovel[1]}")

def collapse_aliases():
    aliases = defaultdict(list)
    for k, v in known_locations.items():
        aliases[v].append(k)

    for loc, names in aliases.items():
        if len(names) == 1:
            continue

        print(f"collapse {loc}")
        all_rels = set()
        for name in names:
            rels = relationships[name]
            for rel in rels:
                for other_name in names:
                    if other_name == name:
                        continue
                    if name in rel[1]:
                        new_names = tuple(other_name if n == name else n for n in rel[1])
                        new_rel = (rel[0], new_names, *rel[2:])
                        all_rels.add(new_rel)
            print(f"  {name} had {rels}")
            all_rels.update(rels)
        print(f"--> {all_rels}")
        for name in names:
            relationships[name] = all_rels

collapse_aliases()

to_check = list(known_locations.keys())
while "X" not in known_locations and len(to_check) > 0:
    new_to_check = []
    for l in to_check:
        resolved = evaluate_relationships(l)
        print(f"{l} resolved {resolved}")
        new_to_check.extend(resolved)
    print(f"Next iter: {new_to_check}")
    to_check = new_to_check

assert False
