import sys

ans1 = 0

def matches(code, pattern):
    if len(pattern) == 0:
        return False

    for i in range(len(code)):
        printed = pattern[i % len(pattern)]
        original = code[i]
        if printed != original and original != "?":
            return False
    return True

assert matches("rgbrgb", "rgb")
assert not matches("rgbrvb", "rgb")
assert matches("r?br?b", "rgb")
assert not matches("r?br?b", "")

def find_shortest(code, symbols, pattern):
    if matches(code, pattern):
        return True, len(pattern)

    if len(pattern) >= len(code):
        return False, None

    min_length = len(code)
    for c in symbols:
        ok, length = find_shortest(code, symbols, pattern + c)
        if ok:
            min_length = min(length, min_length)

    return True, min_length

with open(sys.argv[1]) as f:
    for line in map(str.strip, f):
        code = line
        symbols = set(line)
        symbols.discard("?")

        # Deal with the trivial cases
        if len(symbols) <= 1:
            ans1 += 1
            continue

        # Then recursion?
        # Limit the search space to the symbols which are actually in the code.
        ok, v = find_shortest(code, symbols, "")
        assert ok, code
        ans1 += v

print(ans1)
