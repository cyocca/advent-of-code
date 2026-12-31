from adventofcode.utils import load_list
from dataclasses import dataclass
from typing_extensions import Self
from collections import defaultdict

@dataclass
class PasswordGenerator:

    seed: str
    start: int
    length: int

    @classmethod
    def parse(cls, lines: str, extra_start: int) -> Self:
        return cls(
            seed=lines[0][1],
            # zero-index
            start=int(lines[1][1]) + extra_start - 1,
            length=int(lines[2][1]),
        )

    @property
    def end(self) -> int:
        return self.start + self.length

    def get_starting_index(self, step: int) -> int:
        # The starting index is the sum of natural numbers,
        # since each step adds step characters to the password.
        # Why do we use `step - 1` rather than `step + 1`?
        natural_sum = (step * (step - 1)) // 2

        return natural_sum + len(self.seed)

    def get_step(self, index: int) -> int:
        adjusted_index = index - len(self.seed)

        # To do the inverse, we use the quadratic formula on the natural sum
        zero_indexed_step = int(-1 + (1 + (8 * adjusted_index)) ** 0.5) // 2

        return zero_indexed_step + 1

    def get_seed_index(self, index: int) -> int:
        step = self.get_step(index)
        index_within_group = index - self.get_starting_index(step)
        # We add the characters in reverse order.
        opposite_index = step - index_within_group

        # Why is this `step - 2` rather than `step - 1`?
        seed_index = (step - 2) + opposite_index

        # Trace all the way back to the seed index.
        # This is quite fast since we take a square root at each step.
        if seed_index >= len(self.seed):
            return self.get_seed_index(seed_index)

        return seed_index

    def get_password(self) -> str:
        return ''.join(
            self.seed[self.get_seed_index(i)]
            for i in range(self.start, self.end)
        )

def solve(extra_start: int = 0) -> int:
    return (
        PasswordGenerator
        .parse(
            load_list(parser=lambda line: line.split(": ")),
            extra_start=extra_start
        )
        .get_password()
    )

def part1() -> str:
    return solve()

def part2() -> str:
    return solve(extra_start=100_000_000_000_000)

print(part1())
print(part2())
