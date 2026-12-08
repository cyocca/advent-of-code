from adventofcode.utils import load_list, Point
from typing import Callable

def solve(is_valid_point: Callable[[Point, Point], bool]) -> int:
    forest = load_list(parser=list)
    points = set()

    for y, row in enumerate(forest):
        for x, char in enumerate(row):
            if char == '#':
                points.add(Point(x, y))

    square_count = 0

    for top_left in points:
        # Find possible top right points for the square
        to_consider = [o for o in points if is_valid_point(top_left, o)]

        for top_right in to_consider:
            distance_x = top_right.x - top_left.x
            distance_y = top_right.y - top_left.y

            bottom_left = top_left.translate(x=-distance_y, y=distance_x)
            bottom_right = top_right.translate(x=-distance_y, y=distance_x)

            if bottom_left in points and bottom_right in points:
                square_count += 1

    return square_count

def part1() -> int:
    return solve(
        # Only allow points on the same line to the right
        is_valid_point=lambda point, other: other.x > point.x and other.y == point.y
    )

def part2() -> int:
    return solve(
        # Allow any point to the right or lower, as long as it's not on the same
        # vertical line.
        # Otherwise we'll overcount by including squares where `point` is not the top
        # left and `other` is not the top right.
        is_valid_point=lambda point, other: other.x >= point.x and other.y > point.y
    )

print(part1())
print(part2())
