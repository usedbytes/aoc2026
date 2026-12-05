import sys

from collections import deque
from functools import partial

def op_append(a, v):
    newv = v * 10 + a
    if newv >= 10000:
        return v
    return newv

def op_mul(a, v):
    newv = v * a
    if newv >= 10000:
        return v
    return newv

def op_div(a, v):
    return v // a

def op_oct(v):
    newv = int(oct(v)[2:])
    if newv >= 10000:
        return v
    return newv

def op_bksp(v):
    return v // 10

def op_replace(a, b, v):
    s = str(v)
    return int(s.replace(a, b))

with open(sys.argv[1]) as f:
    for line in map(str.strip, f):
        button_strs = map(lambda s: s.strip("[]"), line.split())

        buttons = []
        for btn in button_strs:
            if len(btn) == 1:
                # digit
                buttons.append(partial(op_append, int(btn)))
            elif btn[0] == "*":
                # mul
                buttons.append(partial(op_mul, int(btn[1])))
            elif btn[0] == "/":
                # div
                buttons.append(partial(op_div, int(btn[1])))
            elif btn == "oct":
                # oct
                buttons.append(op_oct)
            elif btn == "bksp":
                # bksp
                buttons.append(op_bksp)
            else:
                # replace
                buttons.append(partial(op_replace, btn[0], btn[3]))

# Store value, and number of presses to get it
q = deque()
q.append((0, 0))

# part1 stores values reachable in 3 presses or less
part1 = set([0])
# part2 stores all values
part2 = set([0])

while len(q) > 0:
    v, presses = q.popleft()
    for button in buttons:
        newv = button(v)
        if newv not in part2:
            if presses < 3:
                part1.add(newv)
            part2.add(newv)
            q.append((newv, presses + 1))

print(sum(part1))
print(sum(part2))
