import sys

from collections import defaultdict

# Key is:
# (0, coord) for "at"
# (1, start, delta) for "from"
# (2, start, end) for "between"
# (3, start, mid) for "before", derived from "between"
names = defaultdict(set)

replacements = {}

with open(sys.argv[1]) as f:
    for line in map(str.strip, f):
        location, rest = line.split(" is ")
        parts = rest.split()

        if parts[0] == "at":
            x, y = map(int, parts[1].split(","))
            names[(0, (x, y))].add(location)
        elif parts[0] == "between":
            a, b, c = parts[1], location, parts[3]

            # For middle, pick a single order
            ends = sorted((a, c))
            names[(2, *ends)].add(location)

            # Store both versions of "before"
            names[(3, a, b)].add(c)
            names[(3, c, b)].add(a)
        else:
            start = parts[2]
            dx, dy = map(int, parts[0].split(","))

            # Store both directions
            names[(1, start, (dx, dy))].add(location)
            names[(1, location, (-dx, -dy))].add(start)

#for k, v in names.items():
#    print(f"{k}: {v}")

def replace_in_key(t, a, b):
    if t[0] == 2:
        # For between we keep them sorted
        start = b if t[1] == a else a
        end = b if t[2] == a else a
        return (2, *sorted(start, end))

    return tuple(b if v == a else v for v in t)

# Replace a with b
def replace_in_tuple(t, a, b):
    return tuple(b if v == a else v for v in t)

# Replace a with b
def replace_in_set(s, a, b):
    return set(b if v == a else v for v in s)

def full_replace(names, a, b):
    assert a not in replacements
    replacements[a] = b
    new_names = defaultdict(set)
    for k, v in names.items():
        new_names[replace_in_tuple(k, a, b)].update(replace_in_set(v, a, b))
    return new_names

# Flatten aliases
while True:
    flatten = None
    for k, v in names.items():
        if len(v) > 1:
            print(f"Flatten: {k}, {v}")
            flatten = v
            break

    if flatten is not None:
        if "X" in flatten:
            keep = "X"
            flatten.remove("X")
        else:
            keep = flatten.pop()
        for a in flatten:
            names = full_replace(names, a, keep)
    else:
        break

print("After flatten")
for k, v in names.items():
    print(f"{k}: {v}")

print("Replacements")
print(replacements)

known_locations = {}

relationships = defaultdict(set)
for insn, name in names.items():
    assert len(name) == 1
    name = name.pop()

    op = insn[0]
    if op == 0:
        # (0, coord) for "at"
        known_locations[name] = insn[1]
    elif op == 1:
        # (1, start, delta) for "from"
        start = insn[1]
        delta = insn[2]
        relationships[start].add(("delta", (name,), delta))
        # Note: don't add the reverse, names already includes it
    elif op == 2:
        # (2, start, end) for "between"
        # Note: start, end are sorted
        locations = tuple(sorted((insn[1], name, insn[2])))
        for loc in locations:
            relationships[loc].add(("between", locations))
    elif op == 3:
        # (3, start, mid) for "before"
        locations = tuple(sorted((insn[1], insn[2], name)))
        for loc in locations:
            relationships[loc].add(("between", locations))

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
        #print(f"{l} resolved {resolved}")
        new_to_check.extend(resolved)
    #print(f"Next iter: {new_to_check}")
    if new_to_check == []:
        new_to_check = known_locations.keys()
    to_check = new_to_check

r = relationships
rp = replacements
k = known_locations
assert "SHOVEL" in known_locations
shovel = known_locations["SHOVEL"]
print(f"{shovel[0]},{shovel[1]}")

to_check = list(known_locations.keys())
while "X" not in known_locations and len(to_check) > 0:
    new_to_check = []
    for l in to_check:
        resolved = evaluate_relationships(l)
        #print(f"{l} resolved {resolved}")
        new_to_check.extend(resolved)
    #print(f"Next iter: {new_to_check}")
    to_check = new_to_check

if "X" in known_locations:
    print(known_locations["X"])
    assert False

# X is QG, KDFWQ, TBMM 
# ~~PPN is not the key~~

for k, v in known_locations.items():
    print(f"{k} is at {v[0]},{v[1]}")

canonical = set()
for k, rels in relationships.items():
    for rel in rels:
        if rel[0] == "delta":
            start = k
            end = rel[1][0]
            delta = rel[2]
            canonical.add(f"{end} is {delta[0]},{delta[1]} from {start}")
        elif rel[0] == "between":
            a, b, c = sorted(rel[1])
            canonical.add(f"{b} is between {a} and {c}")
for i in canonical:
    print(i)


all_links = set()
for k, rels in relationships.items():
    for rel in rels:
        if rel[0] == "between":
            a, b, c = sorted(rel[1])
            all_links.add((a, b))
            all_links.add((b, c))
        else:
            start = k
            end = rel[1][0]
            a, b = sorted((start, end))
            all_links.add((a, b))

reachable_from_x = set()

def search_from_x(start):
    if start in reachable_from_x:
        return
    reachable_from_x.add(start)

    rels = relationships[start]
    for rel in rels:
        for name in rel[1]:
            search_from_x(name)
search_from_x("X")

with open("out.dot", "w") as f:
    f.write("digraph G {\n")
    f.write("rankdir=LR;\n")
    f.write("node [style=filled];\n")

    for label in known_locations:
        if label not in reachable_from_x:
            continue
        f.write(f'{label} [fillcolor="lightgreen"];\n')
    f.write(f'X [fillcolor="red"];\n')

    for a, b in all_links:
        if a not in reachable_from_x and b not in reachable_from_x:
            continue
        f.write(f"{a} -> {b};\n")
    f.write("}\n")

#MKHDFQ + STK // 2 = QQM
#MKHDFQ + X // 2 = PH

'''
('CVJS', 'WNBTKP', 'X')
('WNQ', 'WVB', 'X')
('MKHDFQ', 'PH', 'X')
('CT', 'VPPH', 'WNQ')

Solution must be via "PH" and "WVB" branches, the others don't connect
'''
