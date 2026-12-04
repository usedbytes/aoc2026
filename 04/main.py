import sys

def valid_length(code, instruction_length):
    # For each instruction position, check all resulting positions match
    # (either "?" or the same other character)
    for i in range(instruction_length):
        req = None
        for idx in range(0, len(code), instruction_length):
            # End of code
            if idx + i >= len(code):
                break

            c = code[idx + i]
            if c != "?":
                if req is not None and req != c:
                    return False
                req = c
    return True

assert valid_length("rgbrgb", 3)
assert not valid_length("rgbrgb", 2)

ans1 = 0
long_code = ""

with open(sys.argv[1]) as f:
    for code in map(str.strip, f):
        long_code += code

        for i in range(1, len(code) + 1):
            if valid_length(code, i):
                ans1 += i
                break

print(ans1)

for i in range(1, len(long_code) + 1):
    if valid_length(long_code, i):
        ans2 = i
        break

print(ans2)
