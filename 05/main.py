import sys

from functools import partial
from itertools import permutations

def op_append(a, s):
    return str(int(s) * 10 + int(a))

def op_mul(a, s):
    return str(int(s) * int(a))

def op_div(a, s):
    return str(int(s) // int(a))

def op_oct(s):
    return oct(int(s))[2:]

def op_bksp(s):
    if len(s) == 1:
        return "0"
    return s[:-1]

def op_replace(a, b, s):
    return s.replace(a, b)

with open(sys.argv[1]) as f:
    for line in map(str.strip, f):
        button_strs = map(lambda s: s.strip("[]"), line.split())

        buttons = []
        for btn in button_strs:
            print(btn)
            if len(btn) == 1:
                # digit
                buttons.append(partial(op_append, btn))
            elif btn[0] == "*":
                # mul
                buttons.append(partial(op_mul, btn[1]))
            elif btn[0] == "/":
                # div
                buttons.append(partial(op_div, btn[1]))
            elif btn == "oct":
                # oct
                buttons.append(op_oct)
            elif btn == "bksp":
                # bksp
                buttons.append(op_bksp)
            else:
                # replace
                buttons.append(partial(op_replace, btn[0], btn[3]))


def do_sequences(buttons, sequence, target_length):
    results = set()
    if len(sequence) == target_length:
        v = "0"
        for s in sequence:
            v = s(v)
            results.add(int(v))
    else:
        for b in buttons:
            results.update(do_sequences(buttons, sequence + [b], target_length))

    return results

ans1 = set()
ans1.update(do_sequences(buttons, [], 1))
ans1.update(do_sequences(buttons, [], 2))
ans1.update(do_sequences(buttons, [], 3))
print(sum(ans1))
