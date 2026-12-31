from adventofcode.utils import load_list, Point, is_valid_point
from dataclasses import dataclass
from typing_extensions import Self

@dataclass
class Mainboard:

    grid: list[list[str]]
    solved: bool = False

    def get_trace(self, point: Point) -> str:
        return self.grid[point.y][point.x]

    def _resolve_trace(self, point: Point) -> str | None:
        neighbors = {
            "up": point.translate(x=0, y=-1),
            "right": point.translate(x=1, y=0),
            "down": point.translate(x=0, y=1),
            "left": point.translate(x=-1, y=0),
        }

        def can_connect(key: str) -> bool | None:
            neighbor = neighbors[key]

            if not is_valid_point(*neighbor.as_tuple(), self.grid):
                return False

            trace = self.get_trace(neighbor)

            # We're not sure if we can connect here yet
            if trace == ".":
                return None

            if trace == "#":
                return False

            if key == "left" and trace in {"F", "L", "-"}:
                return True

            if key == "right" and trace in {"7", "J", "-"}:
                return True

            if key == "up" and trace in {"7", "F", "|"}:
                return True

            if key == "down" and trace in {"L", "J", "|"}:
                return True

            # raise ValueError(f"Unaccounted for {key=}, {trace=}")
            return False

        # breakpoint()

        if (
            (can_connect("down") is True and can_connect("right") is True)
            or (can_connect("up") is False and can_connect("left") is False)
        ):
            return "F"

        if (
            (can_connect("down") is True and can_connect("left") is True)
            or (can_connect("up") is False and can_connect("right") is False)
        ):
            return "7"

        if (
            (can_connect("up") is True and can_connect("right") is True)
            or (can_connect("down") is False and can_connect("left") is False)
        ):
            return "L"

        if (
            (can_connect("up") is True and can_connect("left") is True)
            or (can_connect("down") is False and can_connect("right") is False)
        ):
            return "J"

        if (
            (can_connect("up") is True and can_connect("down") is True)
            or (can_connect("left") is False and can_connect("right") is False)
        ):
            return "|"

        if (
            (can_connect("left") is True and can_connect("right") is True)
            or (can_connect("down") is False and can_connect("up") is False)
        ):
            return "-"

        return None

    def get_resolvable_traces(self) -> dict[Point, str]:
        resolvable_traces = {}

        for y, row in enumerate(self.grid):
            for x, _ in enumerate(row):
                point = Point(x, y)


                if self.get_trace(point) != ".":
                    continue

                trace = self._resolve_trace(point)

                if trace is not None:
                    resolvable_traces[point] = trace

        return resolvable_traces

    def tick(self) -> Self:
        resolvable_traces = self.get_resolvable_traces()

        return type(self)(
            grid=[
                [
                    resolvable_traces[Point(x, y)]
                    if Point(x, y) in resolvable_traces
                    else self.grid[y][x]
                    for x, _ in enumerate(row)
                ]
                for y, row in enumerate(self.grid)
            ],
            # If we can't resolve anything else, we're done
            solved=not resolvable_traces
        )

    def get_print_time(self, point: Point) -> int:
        trace = self.get_trace(point)

        if trace in {"#", "."}:
            base = 0
        elif trace == "|":
            base = 2
        elif trace == "-":
            base = 3
        elif trace == "F":
            base = 5
        elif trace == "7":
            base = 7
        elif trace == "L":
            base = 11
        elif trace == "J":
            base = 13
        else:
            raise ValueError(f"Unknown trace {trace}")

        # result = base * (1 + point.y + (point.x * 1000))
        # breakpoint()
        # return result
        return base * (1 + point.y + (point.x * 1000))

    @property
    def print_time(self) -> int:
        return sum(
            self.get_print_time(Point(x, y))
            for y, row in enumerate(self.grid)
            for x, _ in enumerate(row)
        )

    # @property
    # def print_time(self) -> int:
    #     results = [
    #         self.get_print_time(Point(x, y))
    #         for y, row in enumerate(self.grid)
    #         for x, _ in enumerate(row)
    #     ]

    #     breakpoint()


def part1() -> int:
    mainboard = Mainboard(load_list(parser=list))

    while not mainboard.solved:
        # breakpoint()
        mainboard = mainboard.tick()

    return mainboard.print_time

print(part1())

# F: 5 * (1 + 0 + 0) = 5
# -: 3 * (1 + 0 + 1,000) = 3,003
# 7: 7 * (1 + 0 + 2,000) = 14,007
# |: 2 * (1 + 1 + 0) = 4
# #: 0
# |: 2 * (1 + 1 + 2,000) = 4,004
# L: 11 * (1 + 2 + 0) = 33
# -: 3 * (1 + 2 + 1,000) = 3,009
# J: 13 * (1 + 2 + 2,000) = 26,039
