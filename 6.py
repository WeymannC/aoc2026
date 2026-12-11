from collections import defaultdict

from aocd import get_data

data = get_data(year=2026, day=6)
example = """7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3"""

fixed_coordinates = [(47, 30), (29, 59), (56, 35)]
example_fixed_coordinates = [(11, 20), (10, 22), (12, 20)]

target_node = "2026"
example_target_node = "7"


def parse_input(used_input: str) -> dict[str, set[str]]:
    connections = defaultdict(set)
    for line in used_input.splitlines():
        key, new_connections = line.split("-")
        for connection in new_connections.split(","):
            connections[key].add(connection)
            connections[connection].add(key)

    return connections


def find_corners(connections: dict[str, set[str]]) -> set[str]:
    return { node for node, neighbors in connections.items() if len(neighbors) == 2 }


def remove_edges(connections: dict[str, set[str]]) -> dict[str, set[str]]:
    ends, corners, edges = set(), set(), set()
    for node, neighbors in connections.items():
        if len(neighbors) == 1:
            ends.add(node)
        elif len(neighbors) == 2:
            corners.add(node)
        elif len(neighbors) == 3:
            edges.add(node)

    to_remove = ends if ends else ( corners | edges )
    for node in to_remove:
        neighbors = connections.pop(node)
        for neighbor in neighbors:
            connections[neighbor].remove(node)

    return connections


def get_center(connections: dict[str, set[str]]) -> str:
    while len(connections) > 1:
        connections = remove_edges(connections)

    return next(iter(connections))


def unwrap(connections: dict[str, set[str]]) -> dict[str, tuple[int, int]]:
    first_corner = find_corners(connections).pop()
    grid = {first_corner: (0, 0)} | {node: position for node, position in zip(connections[first_corner], [(0, 1), (1, 0)])}
    last_diagonal = connections[first_corner]
    while len(grid) < len(connections):
        current_diagonal = { node for previous in last_diagonal for node in connections[previous] if node not in grid }
        for node in current_diagonal:
            previous_neighbors = connections[node] & last_diagonal
            if len(previous_neighbors) == 1:
                previous = previous_neighbors.pop()
                x0, y0 = grid[previous]
                if x0 == 0:
                    grid[node] = (0, y0 + 1)
                elif y0 == 0:
                    grid[node] = (x0 + 1, 0)
                else:
                    raise RuntimeError(f"Unexpected unique previous neighbor {(x0, y0)}")
            elif len(previous_neighbors) == 2:
                grid[node] = (max(grid[previous][0] for previous in previous_neighbors), max(grid[previous][1] for previous in previous_neighbors))
        last_diagonal = current_diagonal
    return grid


def solve(xp: tuple[int, int, int], x: tuple[int, int, int], y: tuple[int, int, int]) -> tuple[int, int, int]:
    a = ((xp[2]-xp[0]) - (xp[1]-xp[0])*(y[2]-y[0])/(y[1]-y[0]))/((x[2]-x[0]) - (x[1]-x[0])*(y[2]-y[0])/(y[1]-y[0]))
    b = (xp[1]-xp[0])/(y[1]-y[0]) - a*(x[1]-x[0])/(y[1]-y[0])
    c = xp[0] - a*x[0] - b*y[0]

    return a, b, c

def part_1(used_input: str) -> int:
    connections = parse_input(used_input)
    return int(get_center(connections))


def part_2(used_input: str, used_fixed_coordinates: list[tuple[int, int]], used_target_node: str) -> tuple[int, int]:
    connections = parse_input(used_input)
    grid = unwrap(connections)

    xp = tuple(x for x, _ in used_fixed_coordinates)
    yp = tuple(y for _, y in used_fixed_coordinates)
    xs = tuple(x for x, _ in [grid[node] for node in ["1", "2", "3"]])
    ys = tuple(y for _, y in [grid[node] for node in ["1", "2", "3"]])

    a, b, c = solve(xp, xs, ys)
    d, e, f = solve(yp, xs, ys)

    x, y = grid[used_target_node]
    return (
        a*x + b*y + c,
        d*x + e*y + f,
    )


assert part_1(example) == 6
print(part_1(data))

assert part_2(example, example_fixed_coordinates, example_target_node) == (12, 22)
print(part_2(data, fixed_coordinates, target_node))