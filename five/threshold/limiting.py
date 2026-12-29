"""The limiting corollary, using the integer count on each chain."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import levels
from levels import W, require, packing

S = 10**30


def check(jumps):
    units = previous = total = 0
    count = 0
    for a,h in jumps:
        units += h
        whole = (units + W - 1) // W
        require((whole-1)*W < units <= whole*W and whole >= previous, "ceiling")
        count += whole > previous
        total += (whole - previous)*S // (2*a*(a-1))
        previous = whole
    bound = packing.DENSITY * total / S
    require(9820 * bound > 1, "asymptotic bound")
    print("Nonzero integer jumps", count, "floor after scaling by 10^15", int(bound*10**15))
    return bound


if __name__ == "__main__":
    check(levels.levels())
