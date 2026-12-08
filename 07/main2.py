import sys

from collections import defaultdict
from itertools import combinations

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
            #print(f"Flatten: {k}, {v}")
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

#print("After flatten")
#for k, v in names.items():
#    print(f"{k}: {v}")

#print("Replacements")
#print(replacements)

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

        # Store a canonicalized version for "from"
        # Then we can look for pairs:
        #   (A delta C), (B delta C) --> create (A delta B)
        ref = insn[1]
        dx, dy = insn[2]
        ends = tuple(sorted((ref, name)))
        if ends[0] != ref:
            dx, dy = -dx, -dy

        relationships[ref].add(("delta", ends, (dx, dy)))
        # Note: don't add the reverse, names already includes it; and
        # should produce the same relationship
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
            a, b = r[1]
            dx, dy = r[2]
            if a in known_locations and b not in known_locations:
                # Calculate b = a + delta
                a = known_locations[a]
                x, y = a[0] + dx, a[1] + dy
                known_locations[b] = (x, y)
                resolved.append(b)
            elif b in known_locations and a not in known_locations:
                # Calculate a = b - delta
                b = known_locations[b]
                x, y = b[0] - dx, b[1] - dy
                known_locations[a] = (x, y)
                resolved.append(a)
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

# Part 1

to_check = list(known_locations.keys())
while "SHOVEL" not in known_locations:
    new_to_check = []
    for l in to_check:
        resolved = evaluate_relationships(l)
        new_to_check.extend(resolved)

    if new_to_check == []:
        new_to_check = known_locations.keys()

    to_check = new_to_check

assert "SHOVEL" in known_locations
shovel = known_locations["SHOVEL"]
print(f"{shovel[0]},{shovel[1]}")


# Dragons

r = relationships
rp = replacements
k = known_locations

print(len(k))

def resolve_pass():
    to_check = list(known_locations.keys())
    while len(to_check) > 0:
        new_to_check = []
        for l in to_check:
            resolved = evaluate_relationships(l)
            print(f"{l} resolved {resolved}")
            new_to_check.extend(resolved)
        print(f"Next iter: {new_to_check}")
        to_check = new_to_check

def generate_new_rels():
    while True:
        found_some = False

        # Look for delta pairs which help us make new entries
        for name, rels in relationships.items():
            deltas = list(filter(lambda r: r[0] == "delta", rels))
            if len(deltas) > 1:
                mapped = {}
                for delta in deltas:
                    start, end = delta[1]
                    if start == name:
                        mapped[end] = delta[2]
                    else:
                        mapped[start] = (-delta[2][0], -delta[2][1])
        
                pairs = combinations(mapped.keys(), 2)
                for a, b in pairs:
                    start, end = sorted((a, b))
                    start_dx, start_dy = mapped[start]
                    end_dx, end_dy = mapped[end]
                    dx, dy = end_dx - start_dx, end_dy - start_dy
        
                    new_rel = ("delta", (start, end), (dx, dy))
                    really_new = not (new_rel in relationships[start] or new_rel in relationships[end])
                    if really_new:
                        found_some = True
                    #print(f"New rel: {new_rel}, {new_rel in r[start]}, {new_rel in r[end]}")
        
                    relationships[start].add(new_rel)
                    relationships[end].add(new_rel)

        # Next most complex relationship is two triplets connected
        # by deltas
        #
        #    "middle", (A, B, C)
        #    "middle", (D, E, F)
        #    "delta",  (A, D)
        #    "delta",  (C, F)
        #
        # This allows us to calculate ("delta", (B, E))
        all_triples = set()
        all_deltas = {}
        for _, rels in relationships.items():
            for r in rels:
                if r[0] == "between":
                    all_triples.add(r)
                else:
                    all_deltas[r[1]] = r

        for a, b in combinations(all_triples, 2):
            # Look for deltas between the endpoints of a and b
            start_to_start = tuple(sorted((a[1][0], b[1][0])))
            end_to_end = tuple(sorted((a[1][2], b[1][2])))
            start_to_end = tuple(sorted((a[1][0], b[1][2])))
            end_to_start = tuple(sorted((a[1][2], b[1][0])))
            mid_to_mid = tuple(sorted((a[1][1], b[1][1])))
        
            if start_to_start in all_deltas and end_to_end in all_deltas:
                print("Found quadrilateral", start_to_start, end_to_end)
                d1 = all_deltas[start_to_start]
                d2 = all_deltas[end_to_end]
                dx, dy = ((d1[2][0] + d2[2][0]) // 2, (d1[2][1] + d2[2][1]) // 2)

                ends = mid_to_mid
                new_rel = ("delta", ends, (dx, dy))
                print(f"New rel: {new_rel}, {new_rel in relationships[ends[0]]}, {new_rel in relationships[ends[1]]}")
                really_new = not (new_rel in relationships[ends[0]] or new_rel in relationships[ends[1]])
                if really_new:
                    found_some = True
        
                relationships[ends[0]].add(new_rel)
                relationships[ends[1]].add(new_rel)
            elif start_to_end in all_deltas and end_to_start in all_deltas:
                print("Found quadrilateral", start_to_end, end_to_start)
                d1 = all_deltas[start_to_end]
                d2 = all_deltas[end_to_start]
                dx, dy = ((d1[2][0] + d2[2][0]) // 2, (d1[2][1] + d2[2][1]) // 2)

                ends = mid_to_mid
                new_rel = ("delta", ends, (dx, dy))
                print(f"New rel: {new_rel}, {new_rel in relationships[ends[0]]}, {new_rel in relationships[ends[1]]}")
                really_new = not (new_rel in relationships[ends[0]] or new_rel in relationships[ends[1]])
                if really_new:
                    found_some = True
        
                relationships[ends[0]].add(new_rel)
                relationships[ends[1]].add(new_rel)
            elif start_to_start in all_deltas and mid_to_mid in all_deltas:
                print("Found mid quadrilateral", start_to_start, mid_to_mid)
                d1 = all_deltas[start_to_start]
                d2 = all_deltas[mid_to_mid]
                dx, dy = (d2[2][0] * 2) - d1[2][0], (d2[2][1] * 2) - d1[2][0]
                ends = end_to_end

                new_rel = ("delta", ends, (dx, dy))
                print(f"New rel: {new_rel}, {new_rel in relationships[ends[0]]}, {new_rel in relationships[ends[1]]}")
                really_new = not (new_rel in relationships[ends[0]] or new_rel in relationships[ends[1]])
                if really_new:
                    found_some = True
        
                relationships[ends[0]].add(new_rel)
                relationships[ends[1]].add(new_rel)
            elif end_to_end in all_deltas and mid_to_mid in all_deltas:
                print("Found mid quadrilateral", end_to_end, mid_to_mid)
                d1 = all_deltas[end_to_end]
                d2 = all_deltas[mid_to_mid]
                dx, dy = (d2[2][0] * 2) - d1[2][0], (d2[2][1] * 2) - d1[2][0]
                ends = start_to_start

                new_rel = ("delta", ends, (dx, dy))
                print(f"New rel: {new_rel}, {new_rel in relationships[ends[0]]}, {new_rel in relationships[ends[1]]}")
                really_new = not (new_rel in relationships[ends[0]] or new_rel in relationships[ends[1]])
                if really_new:
                    found_some = True
        
                relationships[ends[0]].add(new_rel)
                relationships[ends[1]].add(new_rel)
            elif start_to_end in all_deltas and mid_to_mid in all_deltas:
                print("Found cross quadrilateral", start_to_start, mid_to_mid)
                d1 = all_deltas[start_to_end]
                d2 = all_deltas[mid_to_mid]
                dx, dy = (d2[2][0] * 2) - d1[2][0], (d2[2][1] * 2) - d1[2][0]
                ends = end_to_start

                new_rel = ("delta", ends, (dx, dy))
                print(f"New rel: {new_rel}, {new_rel in relationships[ends[0]]}, {new_rel in relationships[ends[1]]}")
                really_new = not (new_rel in relationships[ends[0]] or new_rel in relationships[ends[1]])
                if really_new:
                    found_some = True
        
                relationships[ends[0]].add(new_rel)
                relationships[ends[1]].add(new_rel)
            elif end_to_start in all_deltas and mid_to_mid in all_deltas:
                print("Found cross quadrilateral", start_to_start, mid_to_mid)
                d1 = all_deltas[end_to_start]
                d2 = all_deltas[mid_to_mid]
                dx, dy = (d2[2][0] * 2) - d1[2][0], (d2[2][1] * 2) - d1[2][0]
                ends = end_to_start

                new_rel = ("delta", ends, (dx, dy))
                print(f"New rel: {new_rel}, {new_rel in relationships[ends[0]]}, {new_rel in relationships[ends[1]]}")
                really_new = not (new_rel in relationships[ends[0]] or new_rel in relationships[ends[1]])
                if really_new:
                    found_some = True
        
                relationships[ends[0]].add(new_rel)
                relationships[ends[1]].add(new_rel)
        if not found_some:
            break

generate_new_rels()
resolve_pass()
print(len(k))

#to_check = list(known_locations.keys())
#while "X" not in known_locations and len(to_check) > 0:
#    new_to_check = []
#    for l in to_check:
#        resolved = evaluate_relationships(l)
#        #print(f"{l} resolved {resolved}")
#        new_to_check.extend(resolved)
#    #print(f"Next iter: {new_to_check}")
#    to_check = new_to_check

print(len(k))

def regenerate_input():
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

def write_graph(filename):
    all_links = set()
    for k, rels in relationships.items():
        for rel in rels:
            if rel[0] == "between":
                a, b, c = sorted(rel[1])
                all_links.add((a, b, False))
                all_links.add((b, c, False))
            else:
                a, b = rel[1]
                all_links.add((a, b, True))
    
    reachable_from_x = set()
    
    def search_from_x(start):
        if start in reachable_from_x:
            return
        reachable_from_x.add(start)
    
        rels = relationships[start]
        for rel in rels:
            for name in rel[1]:
                search_from_x(name)
    search_from_x("WVB")
    
    with open(filename, "w") as f:
        f.write("digraph G {\n")
        f.write("rankdir=LR;\n")
        f.write("node [style=filled];\n")
    
        for label in known_locations:
            if label not in reachable_from_x:
                continue
            f.write(f'{label} [fillcolor="lightgreen"];\n')
        f.write(f'X [fillcolor="red"];\n')
    
        for a, b, fixed in all_links:
            if a not in reachable_from_x and b not in reachable_from_x:
                continue
            f.write(f"{a} -> {b}{' [style=dashed]' if not fixed else ''};\n")
        f.write("}\n")

write_graph("out.dot")

#MKHDFQ + STK // 2 = QQM
#MKHDFQ + X // 2 = PH

'''
('CVJS', 'WNBTKP', 'X')
('WNQ', 'WVB', 'X')
('MKHDFQ', 'PH', 'X')
('CT', 'VPPH', 'WNQ')

Solution must be via "PH" and "WVB" branches, the others don't connect
'''
