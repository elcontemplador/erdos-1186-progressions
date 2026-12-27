"""Short direct upper-bound check for every width from 186 through 195."""

BASE = (
    "0110001001000011101000101101111011110001011101001000010"
    "0001110100011110111101101000101110000100001001011101000"
    "1011011110110100010111000010000100001110100011110111101"
    "10100010111100010001100100"
)

SHORT_STEPS = (
    "0000111000100001110100010110111101111000101110000100001"
    "0000111010001111011110110100010111010010000100101110100"
    "0111101111011110001011100001000010000111010001011011110"
    "11010001011101001000110010011"
)

# Three equality cases at 192 sites. Counts are through step 45.
FACE = {
    12: (
        "1001000111011010001011101001000010010111010001111011110111100010"
        "1110000100001001011101000101101111011010001011101001000010000111"
        "0100011110111101111000101110100100001001011101000101101110001001"
    ),
    13: (
        "0010001100100011110100010110111101111000101110000100001000011101"
        "0001011011110110100010111010010000100001110100010110111101111000"
        "1011100001000010010111010001111011110110100010111100010011001001"
    ),
    14: (
        "0011001000110011110100010110111101111000101110000100001000011101"
        "0001011011110111100010111000010000100001110100011110111101101000"
        "1011100001000010000111010001111011110110100010111100110001001100"
    ),
}

UPPER = (
    "01001010110111100010111010010000100001110100010110111101111000101"
    "11000010000100101110100010110111101101000101110100100001001011101"
    "00011110111101111000101110000100001001011101000101101110011011001"
)

TARGET = {186: 8, 187: 9, 188: 10, 189: 10, 190: 11, 191: 11, 192: 12, 193: 14, 194: 15, 195: 16}


def hits(s, cut=None):
    if cut is None:
        cut = (len(s) - 1) // 4
    return [
        (i, h)
        for h in range(1, cut + 1)
        for i in range(len(s) - 4 * h)
        if s[i] == s[i + h] == s[i + 2 * h] == s[i + 3 * h] == s[i + 4 * h]
    ]


def check(verbose=False):
    for t, word in FACE.items():
        rows = hits(word, 45)
        if (
            len(word) != 192
            or set(word) != {"0", "1"}
            or len(rows) != t
            or 2 * t + sum(h == 44 for i, h in rows) != 30
        ):
            raise ArithmeticError(("step 44 equality", t))
        if verbose:
            print("192 sites", t, "hits up to 45,", 30 - 2 * t, "of step 44")
    if len(BASE) != 191 or set(BASE) != {"0", "1"}:
        raise ArithmeticError("length or alphabet")
    if len(SHORT_STEPS) != 194 or set(SHORT_STEPS) != {"0", "1"}:
        raise ArithmeticError("short-step example")
    for n, t, a in ((193, 13, 17), (194, 14, 18), (195, 15, 19)):
        w = (SHORT_STEPS + "0")[:n]
        if len(hits(w, 45)) != t or len(hits(w)) != a:
            raise ArithmeticError("short-step count")
        if verbose:
            print(n, "steps up to 45", t, "all steps", a)
    if len(UPPER) != 195 or set(UPPER) != {"0", "1"}:
        raise ArithmeticError("upper witness")
    for n, goal in TARGET.items():
        w = (BASE if n <= 191 else "1" + BASE + "1" if n <= 193 else UPPER)[:n]
        all_hits = hits(w)
        if len(all_hits) != goal or max(h for i, h in all_hits) > 45:
            raise ArithmeticError((n, all_hits))
        if verbose:
            print(n, len(all_hits), all_hits)


if __name__ == "__main__":
    check(verbose=True)
