from adventofcode.utils import load_list
from collections import Counter, defaultdict
from operator import mul
from functools import reduce

def get_counts() -> Counter:
    return Counter(load_list(parser=int))

def part1() -> int:
    return reduce(mul, (
        i
        for i, _count
        in get_counts().most_common(3)
    ))

def part2() -> int:
    return reduce(mul, (
        i
        for i, _count
        in get_counts().most_common()[-3:]
    ))

print(part1())
print(part2())
