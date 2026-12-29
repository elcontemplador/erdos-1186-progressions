"""Four colourings give the upper examples for every length 177 to 198.

The first two are by David Rosa (see EARLY.md). The third is from
../long/witness.py and the fourth is the example in SEVENTEEN.md with a
zero appended. Only upper bounds are checked here, including at 198.
"""
import argparse

ROWS = (
    (
        "011011110111100010111010010000100001110100010110111101101000101110"
        "000100001001011101000101101111011010001011101001000010000111010001"
        "1110111101111000101110000100001001011101000111101"
    ),
    (
        "100100001110100011110111101101000101110100100001001011101000111101"
        "111011010001011101001000010010111010001011011110110100010111000010"
        "00010000111010001111011110110100010111000010011000100"
    ),
    (
        "101100010010000111010001011011110111100010111010010000100001110100"
        "011110111101101000101110000100001001011101000101101111011010001011"
        "1000010000100001110100011110111101101000101111000100011001001"
    ),
    (
        "000010001100101110100011110111101101000101110100100001001011101000"
        "111101111011010001011100001000010000111010001011011110111100010111"
        "000010000100001110100010110111101111000101110100001001101010011100"
    ),
)
COUNTS = (0, 1, 2, 3, 4, 4, 5, 5, 6, 8, 9, 10, 10, 11, 11, 12, 14, 15, 16, 17, 18, 19)


def example(n):
    word = next(s for s in ROWS if len(s) >= n)
    start = int(n in (182, 184, 189, 191))
    return word[start:start+n]


def groups(word):
    # Return one-based positions. The two endpoints determine the step.
    for left, colour in enumerate(word):
        for right in range(left+4, len(word), 4):
            d = (right-left)//4
            if word[left:right+1:d] == colour*5:
                yield tuple(range(left+1, right+2, d))


def check():
    if tuple(map(len, ROWS)) != (181, 185, 193, 198):
        raise ValueError("colouring lengths")
    for n, expected in enumerate(COUNTS, 177):
        w = example(n)
        if len(w) != n or set(w) != {"0", "1"}:
            raise ValueError(("colouring", n))
        found = list(groups(w))
        if len(found) != expected:
            raise ArithmeticError((n, expected, found))
        yield n, w, found


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("length", nargs="?", type=int, choices=range(177, 199))
    length = p.parse_args().length
    print("Sites / hits in this example")
    for n, w, found in check():
        if length is None:
            print(n, len(found))
        elif n == length:
            print(n, len(found))
            print(w)
            for positions in found:
                print(*positions)
    print("Upper examples only. Lower bounds require the searches.")
