from adventofcode.utils import load_list
from dataclasses import dataclass
from collections import defaultdict, deque
from dataclasses import dataclass
from typing_extensions import Self
from adventofcode.utils import Point
from pprint import pprint
from enum import Enum

Graph = dict[str, set[str]]

def get_graph() -> Graph:
    # Map a node to its unique connections
    lines = load_list()
    graph = defaultdict(set)

    for line in lines:
        node, raw_connections = line.split("-")
        connections = raw_connections.split(",")
        graph[node] = graph[node].union(connections)
        # The links don't have direction, so add them both ways
        for connection in connections:
            graph[connection].add(node)

    return graph

def get_distances(start: str, graph: Graph) -> dict[str, int]:
    # Start in a corner with distance 0, then flood outward.
    # The opposite corner has the largest distance.
    # The two remaining corners have the same distance
    queue = deque([(start, 0)])
    distances = {}

    while queue:
        node, distance = queue.popleft()

        if node in distances:
            continue

        distances[node] = distance
        connections = graph[node]

        queue.extend((c, distance + 1) for c in connections)

    return distances

@dataclass
class Corner:

    node: str
    distances: dict[str, int]

    @classmethod
    def from_node(cls, node: str, graph: Graph) -> Self:
        return cls(
            node,
            get_distances(node, graph)
        )

@dataclass
class Pair:

    corner: Corner
    opposite: Corner

    @property
    def same_distance(self) -> set[str]:
        return {n for n, d in self.corner.distances.items() if self.opposite.distances[n] == d}

@dataclass
class Square:

    graph: Graph
    corners: list[Corner]

    @classmethod
    def from_graph(cls, graph: Graph) -> Self:
        # Corners only have two connections
        corners = [n for n in graph if len(graph[n]) == 2]

        assert len(corners) == 4, f"Found {len(corners)} corners"

        return cls(graph, [Corner.from_node(n, graph) for n in corners])

    def get_nodes(self) -> list[str]:
        # Avoid a set for determinism
        return [c.node for c in self.corners]

    def get_corner(self, node: str) -> Corner:
        return next(c for c in self.corners if c.node == node)

    def get_opposite(self, corner: Corner) -> Corner:
        # The opposite corner is the farthest away
        node = max(corner.distances, key=lambda n: corner.distances[n])

        return self.get_corner(node)

    def get_neighbors(self, corner: Corner) -> tuple[Corner, Corner]:
        nodes = self.get_nodes()
        nodes.remove(corner.node)
        nodes.remove(self.get_opposite(corner).node)

        return tuple(self.get_corner(n) for n in nodes)

    @property
    def pairs(self) -> tuple[Pair, Pair]:
        nodes = self.get_nodes()
        first = self.get_corner(nodes.pop())
        first_opposite = self.get_opposite(first)

        nodes.remove(first_opposite.node)

        second = self.get_corner(nodes.pop())
        second_opposite = self.get_corner(nodes.pop())

        assert not nodes, "Had remaining corners"

        return (
            Pair(first, first_opposite),
            Pair(second, second_opposite),
        )

    @property
    def center(self) -> str:
        # We could return the point with coordinates 0,0 instead
        first, second = self.pairs

        # Each pair of corners will have multiple nodes with the same distance (a diagonal),
        # but the intersection of the two pairs produces one (the center).
        intersection = first.same_distance & second.same_distance

        assert len(intersection) == 1

        return intersection.pop()

    def get_coordinates(self, corner: Corner, reverse: bool) -> dict[str, Point]:
        # Get coordinates for every node starting at a corner.
        # Reverse chooses if a given neighbor is on the "left" or the "right"
        # (either could be the "correct" orientation)
        first, second = self.get_neighbors(corner)

        if reverse:
            first, second = second, first

        # If we choose the bottom right corner, the distances look like this
        # 4 3 2
        # 3 2 1
        # 2 1 0
        # We can do the same starting with the neighbors, then diff them to get x and y
        return {
            n: Point(
                (first.distances[n] - corner.distances[n] ) / 2,
                (corner.distances[n] - second.distances[n]) / 2,
            ) for n in self.graph
        }


def part1() -> int:
    return Square.from_graph(get_graph()).center

class Translation(Enum):

    SWAP_AND_MAKE_BOTH_NEGATIVE = "SWAP_AND_MAKE_BOTH_NEGATIVE"
    SWAP_AND_MAKE_Y_NEGATIVE = "SWAP_AND_MAKE_Y_NEGATIVE"
    SWAP_AND_MAKE_X_NEGATIVE = "SWAP_AND_MAKE_X_NEGATIVE"
    SWAP = "SWAP"
    MAKE_BOTH_NEGATIVE = "MAKE_BOTH_NEGATIVE"
    MAKE_Y_NEGATIVE = "MAKE_Y_NEGATIVE"
    MAKE_X_NEGATIVE = "MAKE_X_NEGATIVE"
    NONE = "NONE"

def get_translation(coordinate_distance: Point, expected_distance: Point) -> Translation:
    # Make the biggest changes first so we don't apply a translation that only works for some

    # Swap, make both negative
    if Point(-coordinate_distance.y, -coordinate_distance.x) == expected_distance:
        return Translation.SWAP_AND_MAKE_BOTH_NEGATIVE

    # Swap, make one negative
    if Point(coordinate_distance.y, -coordinate_distance.x) == expected_distance:
        return Translation.SWAP_AND_MAKE_X_NEGATIVE
    if Point(-coordinate_distance.y, coordinate_distance.x) == expected_distance:
        return Translation.SWAP_AND_MAKE_Y_NEGATIVE

    # Only swap
    if Point(coordinate_distance.y, coordinate_distance.x) == expected_distance:
        return Translation.SWAP

    # Make both negative
    if Point(-coordinate_distance.x, -coordinate_distance.y) == expected_distance:
        return Translation.MAKE_BOTH_NEGATIVE

    # Make one negative
    if Point(-coordinate_distance.x, coordinate_distance.y) == expected_distance:
        return Translation.MAKE_X_NEGATIVE
    if Point(coordinate_distance.x, -coordinate_distance.y) == expected_distance:
        return Translation.MAKE_Y_NEGATIVE

    # Same
    if (new := Point(coordinate_distance.x, coordinate_distance.y)) == expected_distance:
        return Translation.NONE

    # Couldn't find a match
    return None

def translate(point: Point, translation: Translation) -> Point:
    # Swap, make both negative
    if translation is Translation.SWAP_AND_MAKE_BOTH_NEGATIVE:
        return Point(-point.y, -point.x)

    # Swap, make one negative
    if translation is Translation.SWAP_AND_MAKE_X_NEGATIVE:
        return Point(point.y, -point.x)
    if translation is Translation.SWAP_AND_MAKE_Y_NEGATIVE:
        return Point(-point.y, point.x)

    # Only swap
    if translation is Translation.SWAP:
        return Point(point.y, point.x)

    # Make both negative
    if translation is Translation.MAKE_BOTH_NEGATIVE:
        return Point(-point.x, -point.y)

    # Make one negative
    if translation is Translation.MAKE_X_NEGATIVE:
        return Point(-point.x, point.y)
    if translation is Translation.MAKE_Y_NEGATIVE:
        return Point(point.x, -point.y)

    # Same
    if translation is Translation.NONE:
        return Point(point.x, point.y)

    raise ValueError(f"Unknown {translation=}")

def get_distance(first: Point, second: Point) -> Point:
    return Point(second.x - first.x, second.y - first.y)

def get_translations(coordinates: dict[str, Point], expected: dict[str, Point]) -> set[Translation]:
    return {
        get_translation(
            get_distance(coordinates[first], coordinates[second]),
            get_distance(expected[first], expected[second])
        )
        for first, second in (
            ("1", "2"),
            ("2", "3"),
            ("1", "3"),
        )
    }

def get_expected_coordinates(start: Point, expected_start: Point, target: Point, translation: Translation) -> set[Translation]:
    # Find the distance between the given coordinates, then translate to the expected ones.
    # e.g. 1 -> 7 to (expected) 1 -> 7
    distance = translate(get_distance(start, target), translation)

    return Point(expected_start.x + distance.x, expected_start.y + distance.y)

def part2(expected: dict[str, Point], key: str) -> int:
    square = Square.from_graph(get_graph())
    # We don't know the correct orientation.
    # Try all of them and rule out ones that are inconsistent.
    for reverse in (False, True):
        for corner in square.corners:
            coordinates = square.get_coordinates(corner, reverse=reverse)
            translations = get_translations(coordinates, expected)

            # We need to be able to find a translation and it needs to apply correctly
            # for all points.
            if len(translations) != 1 or None in translations:
                print(f"Skipping {corner.node} for invalid translations")
                continue

            translation = translations.pop()
            expected_coordinates = {
                get_expected_coordinates(coordinates[first], expected[first], coordinates[second], translation)
                for first, second in (
                    ("1", key),
                    ("2", key),
                    ("3", key),
                )
            }

            if len(expected_coordinates) != 1:
                print(f"Skipping {corner.node} for inconsistent results")
                continue

            return expected_coordinates.pop()


print(part1())

# Sample
# print(part2(
#     {
#         "1": Point(11, 20),
#         "2": Point(10, 22),
#         "3": Point(12, 20),
#     }, "7"
# ))

# Real
print(part2(
    {
        "1": Point(47, 30),
        "2": Point(29, 59),
        "3": Point(56, 35),
    }, "2026"
))
