from adventofcode.utils import load_list, Point, is_valid_point, load_input
from dataclasses import dataclass
from collections import deque
from operator import mul
from functools import reduce
from typing_extensions import Self

@dataclass
class Group:

    grid: list[list[str]]

    @classmethod
    def parse(cls, raw: str) -> Self:
        return cls(
            [list(l) for l in raw.splitlines()]
        )

    @property
    def robot_positions(self) -> list[Point]:
        return [
            Point(x, y)
            for y, row in enumerate(self.grid)
            for x, _ in enumerate(row)
            if self.grid[y][x] == "@"
        ]

    def get_minimum_instructions(self, point: Point) -> int:
        queue = deque([(point, 1)])
        seen = set()

        while queue:
            current, distance = queue.popleft()

            if current in seen:
                continue

            seen.add(current)

            for neighbor in (
                # Right
                current.translate(x=1, y=0),
                # Down
                current.translate(x=0, y=1),
                # Left
                current.translate(x=-1, y=0),
                # Up
                current.translate(x=0, y=-1),
            ):
                if not is_valid_point(*neighbor.as_tuple(), self.grid):
                    continue

                value = self.grid[neighbor.y][neighbor.x]

                if value == "#":
                    continue

                if value == "S":
                    return distance

                queue.append((neighbor, distance + 1))

        raise ValueError(f"Could not find path for {point}")

    @property
    def minimum_instructions(self) -> int:
        return sum(self.get_minimum_instructions(r) for r in self.robot_positions)
        # return {r: self.get_minimum_instructions(r) for r in self.robot_positions}

        # return reduce(mul,( self.get_minimum_instructions(r) for r in self.robot_positions))

@dataclass
class Map:

    groups: list[Group]

    @property
    def minimum_instruction_product(self) -> int:
        return reduce(mul, (g.minimum_instructions for g in self.groups))

def get_map() -> Map:
    input = load_input()
    groups = input.split("\n\n")

    return Map([Group.parse(g) for g in groups])


def part1() -> int:
    return get_map().minimum_instruction_product

print(part1())
