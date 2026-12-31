from dataclasses import dataclass
from adventofcode.utils import Point, load_list
from typing_extensions import Self
from abc import ABC, abstractmethod
from collections import deque
from more_itertools import flatten
from collections import defaultdict

class Location(ABC):

    @classmethod
    @abstractmethod
    def parse(cls, line: str) -> Self | None:
        ...

    @property
    @abstractmethod
    def nodes(self) -> list[str]:
        ...

@dataclass
class ExactLocation(Location):

    node: str
    point: Point

    @classmethod
    def parse(cls, line: str) -> Self | None:
        split = line.split(" is at ")

        if len(split) != 2:
            return None


        node, coords = split
        x, y = coords.split(",")

        return cls(node, Point(int(x), int(y)))

    @property
    def nodes(self) -> list[str]:
        return [self.node]

@dataclass
class RelativeLocation(Location):

    node: str
    other_node: str
    distance: Point

    @classmethod
    def parse(cls, line: str) -> Self | None:
        split = line.split(" is ")

        if len(split) != 2:
            return None

        node, distance_and_other_node = split
        second_split = distance_and_other_node.split(" from ")

        if len(second_split) != 2:
            return None

        distance, other_node = second_split
        x, y = distance.split(",")

        return cls(node, other_node, Point(int(x), int(y)))

    def to_reverse(self) -> Self:
        return type(self)(
            self.other_node,
            self.node,
            Point(-self.distance.x, -self.distance.y)
        )

    @property
    def nodes(self) -> list[str]:
        return [self.node, self.other_node]

@dataclass
class BetweenLocation(Location):

    node: str
    other_nodes: tuple[str, str]

    @classmethod
    def parse(cls, line: str) -> Self | None:
        split = line.split(" is between ")

        if len(split) != 2:
            return None

        node, other_nodes = split
        second_split = other_nodes.split(" and ")

        if len(second_split) != 2:
            return None

        return cls(node, tuple(second_split))

    @property
    def nodes(self) -> list[str]:
        return [self.node, *self.other_nodes]

def parse_location(line: str) -> Location:
    attempts = (
        location_type.parse(line)
        for location_type in Location.__subclasses__()
    )
    valid_locations = [l for l in attempts if l is not None]

    if not valid_locations:
        raise ValueError(f"No locations parsed: {line}")

    if len(valid_locations) > 1:
        raise ValueError(f"Multiple locations parsed: {line}")

    return valid_locations[0]

# def get_point(node: str, node_to_location: dict[str, Location]) -> Point:
#     location = node_to_location[node]

#     if isinstance(location, ExactLocation):
#         return location.point

#     if isinstance(location, RelativeLocation):
#         point = get_point(location.other_node, node_to_location)
#         return Point(point.x + location.distance.x, point.y + location.distance.y)

#     if isinstance(location, BetweenLocation):
#         others = [get_point(n, node_to_location) for n in location.other_nodes]

#         return Point(
#             (others[0].x + others[1].x) // 2,
#             (others[0].y + others[1].y) // 2,
#         )

#     return ValueError(f"Unknown location type: {type(location)}")

# def get_coordinates(node: str) -> int:
#     locations = [parse_location(l) for l in load_list()]
#     reverse_relative = [l.to_reverse() for l in locations if isinstance(l, RelativeLocation)]
#     node_to_location = {l.node: l for l in (*locations, *reverse_relative)}

#     return get_point(node, node_to_location)

# def get_point(node: str, node_to_location: dict[str, Location], coordinates: dict[str, Point]) -> None:
#     if node in coordinates:
#         return coordinates[node]

#     location = node_to_location[node]

#     if isinstance(location, ExactLocation):
#         result = location.point
#     elif isinstance(location, RelativeLocation):
#         point = get_point(location.other_node, node_to_location, coordinates)
#         result = Point(point.x + location.distance.x, point.y + location.distance.y)
#     elif isinstance(location, BetweenLocation):
#         others = [get_point(n, node_to_location, coordinates) for n in location.other_nodes]

#         result = Point(
#             (others[0].x + others[1].x) // 2,
#             (others[0].y + others[1].y) // 2,
#         )
#     else:
#         return ValueError(f"Unknown location type: {type(location)}")

#     coordinates[node] = result
#     return result

def get_point(node: str, node_to_location: dict[str, Location], coordinates: dict[str, Point]) -> None:
    if node in coordinates:
        return coordinates[node]

    location = node_to_location[node]

    if isinstance(location, ExactLocation):
        result = location.point
    elif isinstance(location, RelativeLocation):
        point = get_point(location.other_node, node_to_location, coordinates)
        result = Point(point.x + location.distance.x, point.y + location.distance.y)
    elif isinstance(location, BetweenLocation):
        others = [get_point(n, node_to_location, coordinates) for n in location.other_nodes]

        result = Point(
            (others[0].x + others[1].x) // 2,
            (others[0].y + others[1].y) // 2,
        )
    else:
        return ValueError(f"Unknown location type: {type(location)}")

    coordinates[node] = result
    return result

# def get_coordinates(node: str) -> int:
#     locations = [parse_location(l) for l in load_list()]
#     node_to_location = {l.node: l for l in locations}

#     nodes = flatten(l.nodes for l in locations)
#     coordinates = {}

#     for node in nodes:
#         get_point(node, node_to_location, coordinates)

#     return coordinates[node]

def try_location(location: Location, node_to_locations: dict[str, list[Location]], coordinates: dict[str, Point | None]) -> Point | None:
    print(f"Trying {location=}")
    if isinstance(location, ExactLocation):
        return location.point

    if isinstance(location, RelativeLocation):
        point = get_point(location.other_node, node_to_locations, coordinates)

        if point is None:
            return None

        return Point(point.x + location.distance.x, point.y + location.distance.y)

    if isinstance(location, BetweenLocation):
        others = [get_point(n, node_to_locations, coordinates) for n in location.other_nodes]

        if any(p is None for p in others):
            return None

        return Point(
            (others[0].x + others[1].x) // 2,
            (others[0].y + others[1].y) // 2,
        )


    raise ValueError(f"Unknown location type: {type(location)}")

# def get_point(node: str, node_to_locations: dict[str, list[Location]], coordinates: dict[str, Point | None]) -> None:
#     print(node)
#     if node in coordinates:
#         return coordinates[node]

#     # If we get back to this one, we can't find the answer (it's a loop)
#     coordinates[node] = None
#     locations = node_to_locations[node]

#     for location in locations:
#         result = try_location(location, node_to_locations, coordinates)

#         if result is not None:
#             return result

#     return None

def get_coordinates(node: str) -> int:
    locations = [parse_location(l) for l in load_list()]
    reverse_relative = [l.to_reverse() for l in locations if isinstance(l, RelativeLocation)]
    node_to_locations = defaultdict(list)

    for location in (*locations, *reverse_relative):
        node_to_locations[location.node].append(location)

    # breakpoint()
    return get_point(node, node_to_locations, coordinates={})



def part1() -> int:
    return get_coordinates("SHOVEL")

def part2() -> int:
    return get_coordinates("X")

# print(part1())
# print(part2())

dependencies = defaultdict(set)
locations = [parse_location(l) for l in load_list()]

# for location in locations:
#     if isinstance(location, ExactLocation):
#         continue

#     if isinstance(location, RelativeLocation):
#         dependencies[location.node].add(location.other_node)
#         continue

#     if isinstance(location, BetweenLocation):
#         dependencies[location.node].update(location.other_nodes)
#         continue

#     raise ValueError(f"Unknown location type {type(location)}")

for location in locations:
    if isinstance(location, ExactLocation):
        continue

    if isinstance(location, RelativeLocation):
        dependencies[location.other_node].add(location.node)
        continue

    if isinstance(location, BetweenLocation):
        for node in location.other_nodes:
            dependencies[node].add(location.node)
        continue

    raise ValueError(f"Unknown location type {type(location)}")

exact_locations = [l for l in locations if isinstance(l, ExactLocation)]
coordinates = {l.node: l.point for l in exact_locations}
node_to_location = {l.node: l for l in locations}
queue = deque(exact_locations)

# while queue:
#     node = queue.pop()
#     print(f"Processing {node}")
#     location = node_to_location[node]

#     get_point(node, node_to_location, coordinates)
#     queue.extend(dependencies.pop(node, []))

# print(coordinates["SHOVEL"])

nodes = set(flatten(l.nodes for l in locations))
nodes_without_locations = {n for n in nodes if n not in node_to_location}
breakpoint()

# There are
#   870 nodes
#   119 exact locations
#   344 relative locations
#   320 between locations
#   278 nodes without locations
