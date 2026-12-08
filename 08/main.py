import math
import sys

from functools import cache

with open(sys.argv[1]) as f:
    for line in map(str.strip, f):
        label, value = line.split(": ")
        if label == "Seed":
            seed = value
        elif label == "Password start":
            password_start = int(value)
        elif label == "Password length":
            password_length = int(value)

# Get the input start index and output start index of the step that generated 'idx'
def get_step(idx):
    assert idx >= len(seed)
    out_offset = idx - len(seed)

    # Quadratic equation to solve (n * (n + 1) // 2) to get the step
    n = int((-1 + math.sqrt(1 - 4 * 1 * (-2 * out_offset))) / 2)

    return (n, len(seed) + (n * (n + 1)) // 2)

@cache
def get_letter(idx):
    if idx < len(seed):
        return seed[idx]
    
    in_start, out_start = get_step(idx)
    in_len = in_start

    out_offset = idx - out_start
    in_offset = in_start + in_len - out_offset

    return get_letter(in_offset)

def get_password(start, length):
    start = start - 1
    return "".join(get_letter(i) for i in range(start, start + length)) 

print(get_password(password_start, password_length))

print(get_password(password_start + 100000000000000, password_length))
