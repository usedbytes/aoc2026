import sys

wp_value = {
        "r": 0,
        "o": 1,
        "y": 2,
        "g": 3,
        "b": 4,
        "v": 5,
}

with open(sys.argv[1]) as f:
    program = f.read().strip()

    ans = 0
    wp1 = 0 # start at r
    for c in program:
        wp2 = wp_value[c]
        distance = wp2 - wp1
        if distance <= 0:
            distance += 6
        ans += distance
        wp1 = wp2
    print(ans)
