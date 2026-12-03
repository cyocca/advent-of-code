from adventofcode.utils import load_input
from collections import Counter, defaultdict
from typing import Callable

_CYCLE = {l: i for i, l in enumerate('roygbv')}
_FIRST_LETTER = next(iter(_CYCLE))

def get_distance(current_letter: str, next_letter: str) -> int:
    # r -> y
    distance = _CYCLE[next_letter] - _CYCLE[current_letter]

    # r -> r has distance 0, so it's the cycle length
    # y -> r goes "backwards", we have to wrap around
    if distance <= 0:
        distance = len(_CYCLE) + distance

    return distance

# Initial solutions
# def part1() -> int:
#     program = load_input()

#     current_letter = _FIRST_LETTER
#     total_distance = 0

#     for next_letter in program:
#         distance = get_distance(current_letter, next_letter)

#         total_distance += distance
#         current_letter = next_letter

#     return total_distance

# def part2() -> int:
#     program = load_input()

#     counts = defaultdict(int)
#     total_distance = 0

#     for letter in program:
#         counts[letter] += 1

#     cur = _FIRST_LETTER
#     while counts:
#         next_letter = max(counts, key=lambda l: get_distance(cur, l))
#         next_letter_count = counts.pop(next_letter)

#         # Thought this shortcut would be faster, doesn't seem to be the case
#         total_distance += get_distance(cur, next_letter)
#         total_distance += len(_CYCLE) * max(next_letter_count - 1, 0)

#         cur = next_letter

#     return total_distance

# Reusable solution
def solve(get_next_letter: Callable[[str], str | None]) -> int:
    current_letter = _FIRST_LETTER
    total_distance = 0

    while next_letter := get_next_letter(current_letter):
        distance = get_distance(current_letter, next_letter)

        total_distance += distance
        current_letter = next_letter

    return total_distance

def part1() -> int:
    program = iter(load_input())
    return solve(lambda _: next(program, None))

def part2() -> int:
    program = load_input()

    counts = defaultdict(int)
    for letter in program:
        counts[letter] += 1

    def get_next_letter(current_letter: str) -> str:
        if not counts:
            return None

        next_letter = max(counts, key=lambda l: get_distance(current_letter, l))
        counts[next_letter] -= 1

        if counts[next_letter] == 0:
            counts.pop(next_letter)

        return next_letter

    return solve(get_next_letter)

print(part1())
print(part2())
